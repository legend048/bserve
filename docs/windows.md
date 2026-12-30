# Windows Support

Blood's Windows x86-64 target (`x86_64-pc-windows-msvc`) is marked **experimental** in Blood `0.x`.

## Prerequisites for Native Windows Builds
To compile `bserve.exe` natively on Windows 10/11 x86-64:
1. **Blood `v0.0.27`** (`blood-0.0.27-windows-x86_64.zip`).
2. **Clang 16+** and **`lld-link.exe`** on `PATH` (or `BLOOD_CC`).
3. **Visual Studio Build Tools** with the C++ desktop workload and a Windows 10 or 11 SDK.

## Building on Windows (Once Prerequisites Are Installed)
```powershell
blood check --all-errors
blood test --engine native --all-reaching
blood build bserve.main --release -o target\bserve.exe
```

## WSL2 Development Alternative
If native Windows LLVM/MSVC Build Tools are not installed, you can build and run the Linux x86_64 binary inside WSL2 (`Ubuntu-24.04`) and access it from Windows browsers at `http://127.0.0.1:8080`.

## Status
- The `src/paths.blood` module includes Windows reserved filename checks (`CON`, `PRN`, `AUX`, `NUL`, `COM1..9`, `LPT1..9`, trailing `.` or space, NTFS `:` streams).
- Native Windows compilation and runtime testing have not yet been executed on this machine due to missing `clang.exe`, `lld-link.exe`, and MSVC Build Tools.
