import os
import pathlib
import subprocess
import tempfile
import unittest


INSTALLER = pathlib.Path(__file__).resolve().parents[1] / "install.sh"


class InstallerRecoveryTests(unittest.TestCase):
    def test_piped_installer_recovers_from_existing_non_git_directory(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = pathlib.Path(temp_dir)
            home = root / "home"
            install_dir = home / ".local" / "share" / "termcolor-manager"
            install_dir.mkdir(parents=True)
            (install_dir / "stale-file").write_text("keep me", encoding="utf-8")

            fake_bin = root / "bin"
            fake_bin.mkdir()
            python_stub = fake_bin / "python3"
            python_stub.write_text(
                "#!/bin/sh\n"
                "if [ \"$1\" = '-m' ] && [ \"$2\" = 'venv' ]; then\n"
                "  mkdir -p \"$3/bin\"\n"
                "  printf '#!/bin/sh\\nexit 0\\n' > \"$3/bin/python\"\n"
                "  chmod +x \"$3/bin/python\"\n"
                "fi\n",
                encoding="utf-8",
            )
            python_stub.chmod(0o755)

            git_stub = fake_bin / "git"
            git_stub.write_text(
                "#!/bin/sh\n"
                "if [ \"$1\" = 'clone' ]; then\n"
                "  mkdir -p \"$3/src/termcolor_manager\"\n"
                "  printf '[project]\\n' > \"$3/pyproject.toml\"\n"
                "fi\n",
                encoding="utf-8",
            )
            git_stub.chmod(0o755)

            env = os.environ.copy()
            env["HOME"] = str(home)
            env["INSTALLER"] = str(INSTALLER)
            env["PATH"] = f"{fake_bin}{os.pathsep}{env['PATH']}"
            result = subprocess.run(
                ["bash", "-c", 'cat "$INSTALLER" | bash'],
                cwd=root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("not a Git checkout", result.stdout)
            self.assertIn("Installation complete", result.stdout)
            self.assertTrue((install_dir / "pyproject.toml").is_file())
            preserved = list(home.glob(".local/share/termcolor-manager.backup.*/previous-install/stale-file"))
            self.assertEqual(len(preserved), 1)


if __name__ == "__main__":
    unittest.main()
