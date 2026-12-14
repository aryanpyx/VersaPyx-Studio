using System;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows.Forms;

namespace VersaPyxLauncher
{
    internal static class Program
    {
        [DllImport("kernel32.dll")]
        private static extern bool AttachConsole(int dwProcessId);

        [STAThread]
        private static int Main(string[] args)
        {
            string exeDir = AppDomain.CurrentDomain.BaseDirectory.TrimEnd(Path.DirectorySeparatorChar);
            string workspaceRoot = LocateWorkspace(exeDir);
            if (workspaceRoot == null)
            {
                MessageBox.Show(
                    "Could not locate VersaPyx Studio workspace (.venv and engine\\desktop_app.py).",
                    "VersaPyx Studio",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error
                );
                return 1;
            }

            bool isCheck = Array.Exists(args, a => string.Equals(a, "--check", StringComparison.OrdinalIgnoreCase));
            if (isCheck) AttachConsole(-1);
            string pyw = Path.Combine(workspaceRoot, ".venv", "Scripts", "pythonw.exe");
            string py = Path.Combine(workspaceRoot, ".venv", "Scripts", "python.exe");
            string runner = isCheck ? (File.Exists(py) ? py : pyw) : (File.Exists(pyw) ? pyw : py);

            if (!File.Exists(runner))
            {
                MessageBox.Show(
                    "Python environment not found at: " + Path.Combine(workspaceRoot, ".venv\\Scripts"),
                    "VersaPyx Studio",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error
                );
                return 1;
            }

            string extraArgs = args.Length > 0 ? " " + string.Join(" ", QuoteArgs(args)) : "";
            var psi = new ProcessStartInfo
            {
                FileName = runner,
                Arguments = "-m engine.desktop_app" + extraArgs,
                WorkingDirectory = workspaceRoot,
                UseShellExecute = false,
                CreateNoWindow = true,
                RedirectStandardOutput = isCheck,
                RedirectStandardError = isCheck
            };
            psi.EnvironmentVariables["PYTHONPATH"] = workspaceRoot;

            using (var proc = Process.Start(psi))
            {
                if (proc == null) return 1;
                if (isCheck)
                {
                    string stdout = proc.StandardOutput.ReadToEnd();
                    string stderr = proc.StandardError.ReadToEnd();
                    proc.WaitForExit();
                    if (!string.IsNullOrEmpty(stdout)) Console.Write(stdout);
                    if (!string.IsNullOrEmpty(stderr)) Console.Error.Write(stderr);
                    return proc.ExitCode;
                }

                // Catch immediate startup crashes instead of failing silently
                if (proc.WaitForExit(1800) && proc.ExitCode != 0)
                {
                    string logPath = Path.Combine(workspaceRoot, "logs", "desktop_app.log");
                    string details = File.Exists(logPath)
                        ? "See log for details:\n" + logPath
                        : "Ensure .venv and dist/ are present cleanly.";
                    MessageBox.Show(
                        "VersaPyx Studio failed to start (exit code " + proc.ExitCode + ").\n\n" + details,
                        "VersaPyx Studio",
                        MessageBoxButtons.OK,
                        MessageBoxIcon.Error
                    );
                    return proc.ExitCode;
                }
            }
            return 0;
        }

        private static string[] QuoteArgs(string[] args)
        {
            string[] quoted = new string[args.Length];
            for (int i = 0; i < args.Length; i++)
            {
                string a = args[i] ?? "";
                quoted[i] = a.IndexOfAny(new[] { ' ', '\t', '"' }) >= 0 ? "\"" + a.Replace("\"", "\\\"") + "\"" : a;
            }
            return quoted;
        }

        private static string LocateWorkspace(string startDir)
        {
            foreach (string seed in new[] { startDir, Directory.GetCurrentDirectory() })
            {
                DirectoryInfo cur = new DirectoryInfo(seed);
                for (int i = 0; i < 6 && cur != null; i++)
                {
                    if (File.Exists(Path.Combine(cur.FullName, "engine", "desktop_app.py")) &&
                        Directory.Exists(Path.Combine(cur.FullName, ".venv")))
                    {
                        return cur.FullName;
                    }
                    cur = cur.Parent;
                }
            }
            return null;
        }
    }
}
