using System;
using System.Runtime.InteropServices;

namespace SpartanHelper {
    class Program {
        [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Auto)]
        private class MEMORYSTATUSEX {
            public uint dwLength;
            public uint dwMemoryLoad;
            public ulong ullTotalPhys;
            public ulong ullAvailPhys;
            public ulong ullTotalPageFile;
            public ulong ullAvailPageFile;
            public ulong ullTotalVirtual;
            public ulong ullAvailVirtual;
            public ulong ullAvailExtendedVirtual;
            public MEMORYSTATUSEX() {
                this.dwLength = (uint)Marshal.SizeOf(typeof(MEMORYSTATUSEX));
            }
        }

        [return: MarshalAs(UnmanagedType.Bool)]
        [DllImport("kernel32.dll", CharSet = CharSet.Auto, SetLastError = true)]
        static extern bool GlobalMemoryStatusEx([In, Out] MEMORYSTATUSEX lpBuffer);

        static void Main(string[] args) {
            MEMORYSTATUSEX memStatus = new MEMORYSTATUSEX();
            if (GlobalMemoryStatusEx(memStatus)) {
                Console.WriteLine("System Memory Info:");
                Console.WriteLine("Total Physical: " + (memStatus.ullTotalPhys / 1024 / 1024) + " MB");
                Console.WriteLine("Available Physical: " + (memStatus.ullAvailPhys / 1024 / 1024) + " MB");
                Console.WriteLine("Memory Load: " + memStatus.dwMemoryLoad + "%");
            } else {
                Console.WriteLine("Failed to get memory status.");
            }
        }
    }
}
