import ctypes
from ctypes import wintypes
import os

rstrtmgr = ctypes.WinDLL('rstrtmgr')

CCH_RM_MAX_APP_NAME = 255
CCH_RM_MAX_SVC_NAME = 63

class RM_UNIQUE_PROCESS(ctypes.Structure):
    _fields_ = [
        ('dwProcessId', wintypes.DWORD),
        ('ProcessStartTime', wintypes.FILETIME)
    ]

class RM_PROCESS_INFO(ctypes.Structure):
    _fields_ = [
        ('Process', RM_UNIQUE_PROCESS),
        ('strAppName', wintypes.WCHAR * (CCH_RM_MAX_APP_NAME + 1)),
        ('strServiceShortName', wintypes.WCHAR * (CCH_RM_MAX_SVC_NAME + 1)),
        ('ApplicationType', wintypes.DWORD),
        ('AppStatus', wintypes.DWORD),
        ('TSSessionId', wintypes.DWORD),
        ('bRestartable', wintypes.BOOL)
    ]

def get_locking_processes(file_path):
    session_handle = wintypes.DWORD()
    session_key = (wintypes.WCHAR * 33)()
    
    res = rstrtmgr.RmStartSession(ctypes.byref(session_handle), 0, session_key)
    if res != 0:
        print("RmStartSession failed:", res)
        return []
    
    try:
        path_arr = (wintypes.LPCWSTR * 1)(os.path.abspath(file_path))
        res = rstrtmgr.RmRegisterResources(session_handle, 1, path_arr, 0, None, 0, None)
        if res != 0:
            print("RmRegisterResources failed:", res)
            return []
        
        n_proc_info_needed = wintypes.UINT(0)
        n_proc_info = wintypes.UINT(0)
        reboot_reasons = wintypes.DWORD()
        
        res = rstrtmgr.RmGetList(session_handle, ctypes.byref(n_proc_info_needed), ctypes.byref(n_proc_info), None, ctypes.byref(reboot_reasons))
        if res == 234: # ERROR_MORE_DATA
            proc_info_array = (RM_PROCESS_INFO * n_proc_info_needed.value)()
            n_proc_info.value = n_proc_info_needed.value
            res = rstrtmgr.RmGetList(session_handle, ctypes.byref(n_proc_info_needed), ctypes.byref(n_proc_info), proc_info_array, ctypes.byref(reboot_reasons))
            if res == 0:
                procs = []
                for i in range(n_proc_info.value):
                    pi = proc_info_array[i]
                    procs.append((pi.Process.dwProcessId, pi.strAppName))
                return procs
        elif res == 0:
            return []
        else:
            print("RmGetList failed:", res)
            return []
    finally:
        rstrtmgr.RmEndSession(session_handle)

p = r"D:\MyData\projects\01-活跃项目\07_外贸业务\10_对外交付\ATS_Elevator_Catalog_2026\ATS_Elevator_Catalog_2026_EN.pdf"
procs = get_locking_processes(p)
print(f"Locking processes for {p}:")
for pid, name in procs:
    print(f"  PID: {pid}, Name: {name}")
