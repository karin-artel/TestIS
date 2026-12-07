import ctypes
import time
from ctypes import wintypes


user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

EnumWindowsProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
EnumChildProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

WM_SETTEXT = 0x000C
WM_CHAR = 0x0102
WM_COMMAND = 0x0111
BM_CLICK = 0x00F5
CB_GETCOUNT = 0x0146
CB_GETCURSEL = 0x0147
CB_GETLBTEXT = 0x0148
CB_GETLBTEXTLEN = 0x0149
CB_SELECTSTRING = 0x014D
CB_FINDSTRINGEXACT = 0x0158
CB_SETCURSEL = 0x014E
CB_SHOWDROPDOWN = 0x014F
CB_ERR = -1
CBN_SELCHANGE = 1
CBN_SELENDOK = 9
CBN_CLOSEUP = 8
VK_HOME = 0x24
VK_DOWN = 0x28
VK_ESCAPE = 0x1B
VK_END = 0x23
VK_TAB = 0x09
VK_SHIFT = 0x10
GA_ROOT = 2
INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
SW_RESTORE = 9
CF_UNICODETEXT = 13
GMEM_MOVEABLE = 0x0002

user32.SendMessageW.argtypes = [
    wintypes.HWND,
    wintypes.UINT,
    wintypes.WPARAM,
    wintypes.LPARAM,
]
user32.SendMessageW.restype = wintypes.LPARAM
user32.SetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPCWSTR]
user32.SetWindowTextW.restype = wintypes.BOOL
user32.PostMessageW.argtypes = [
    wintypes.HWND,
    wintypes.UINT,
    wintypes.WPARAM,
    wintypes.LPARAM,
]
user32.PostMessageW.restype = wintypes.BOOL
user32.GetParent.argtypes = [wintypes.HWND]
user32.GetParent.restype = wintypes.HWND
user32.GetDlgCtrlID.argtypes = [wintypes.HWND]
user32.GetDlgCtrlID.restype = ctypes.c_int
user32.SetFocus.argtypes = [wintypes.HWND]
user32.SetFocus.restype = wintypes.HWND
user32.OpenClipboard.argtypes = [wintypes.HWND]
user32.OpenClipboard.restype = wintypes.BOOL
user32.EmptyClipboard.argtypes = []
user32.EmptyClipboard.restype = wintypes.BOOL
user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
user32.SetClipboardData.restype = wintypes.HANDLE
user32.CloseClipboard.argtypes = []
user32.CloseClipboard.restype = wintypes.BOOL
kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
kernel32.GlobalAlloc.restype = wintypes.HANDLE
kernel32.GlobalLock.argtypes = [wintypes.HANDLE]
kernel32.GlobalLock.restype = wintypes.LPVOID
kernel32.GlobalUnlock.argtypes = [wintypes.HANDLE]
kernel32.GlobalUnlock.restype = wintypes.BOOL

FIELD_ROW_TOLERANCE = 14


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class _INPUTUNION(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("u", _INPUTUNION)]


class GUITHREADINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("flags", wintypes.DWORD),
        ("hwndActive", wintypes.HWND),
        ("hwndFocus", wintypes.HWND),
        ("hwndCapture", wintypes.HWND),
        ("hwndMenuOwner", wintypes.HWND),
        ("hwndMoveSize", wintypes.HWND),
        ("hwndCaret", wintypes.HWND),
        ("rcCaret", wintypes.RECT),
    ]


user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
user32.SendInput.restype = wintypes.UINT
user32.GetGUIThreadInfo.argtypes = [wintypes.DWORD, ctypes.POINTER(GUITHREADINFO)]
user32.GetGUIThreadInfo.restype = wintypes.BOOL
user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
user32.GetAncestor.restype = wintypes.HWND
user32.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
user32.AttachThreadInput.restype = wintypes.BOOL
user32.IsChild.argtypes = [wintypes.HWND, wintypes.HWND]
user32.IsChild.restype = wintypes.BOOL


def login_to_app(process_id, config, timeout=30):
    login_window = wait_for_login_window(process_id, timeout)

    database_name = config["database"]
    print(f"Typing database '{database_name}'...")
    type_database(login_window, database_name)

    # Selecting a database can make Planner rebuild or re-show the dialog.
    login_window = wait_for_login_window(process_id, 5)
    print("Filling login name...")
    set_text_field_by_label(login_window, "Login name:", config["login_name"])
    print("Filling password...")
    set_text_field_by_label(login_window, "Password:", config["sql_password"])
    print("Submitting login...")
    press_key(0x0D)  # ENTER
    print("Login submitted")


def get_login_error(process_id, timeout=10):
    """Return the text of a login error / validation popup, or None.

    A refused login (bad license, empty database, wrong password, ...) raises a
    message box; its text is the reason. A successful login shows no popup, so
    None means the login was accepted. The popup is dismissed with OK either way.
    """
    popup = wait_for_popup_window(process_id, timeout)
    if not popup:
        return None

    error_text = get_popup_text(popup).strip()
    click_button(popup, "OK")
    return error_text or "login failed (popup with no message)"


def wait_for_popup_window(process_id, timeout=10):
    end_time = time.time() + timeout

    while time.time() < end_time:
        popup = find_popup_window(process_id)
        if popup:
            user32.ShowWindow(popup, SW_RESTORE)
            user32.SetForegroundWindow(popup)
            return popup

        time.sleep(0.5)

    return None


def find_popup_window(process_id):
    matches = []

    def callback(hwnd, lparam):
        if not user32.IsWindowVisible(hwnd):
            return True

        window_process_id = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(window_process_id))

        if window_process_id.value != process_id:
            return True

        title = get_window_text(hwnd)
        if "login" in title.lower():
            return True

        if find_child_by_text(hwnd, "OK") and get_popup_text(hwnd):
            matches.append(hwnd)
            return False

        return True

    user32.EnumWindows(EnumWindowsProc(callback), 0)
    return matches[0] if matches else None


def get_popup_text(parent_hwnd):
    text_parts = []

    for child in get_child_windows(parent_hwnd):
        text = normalize_control_text(get_window_text(child)).strip()
        if text and text not in {"OK", "Cancel", "Windows Security", "Advanced"}:
            text_parts.append(text)

    return " ".join(text_parts)


def type_database(parent_hwnd, database_name):
    """Type ``database_name`` into the login dialog's "Database:" field.

    Planner's database field is an editable WinForms combo that doesn't answer
    the Win32 combo messages, so instead of picking from the list we type the
    name in, the same way the login name and password are filled.
    """
    label = find_child_by_text(parent_hwnd, "Database:")
    if not label:
        raise RuntimeError(
            "Could not find label 'Database:' in the login window. "
            f"Available controls: {describe_child_windows(parent_hwnd)}"
        )

    field = find_database_combo(parent_hwnd, label)
    if not field:
        raise RuntimeError(
            "Could not find the database field next to 'Database:'. "
            f"Available controls: {describe_child_windows(parent_hwnd)}"
        )

    # Type it the way a person does: give the field keyboard focus without
    # clicking it (a click opens the list, and the list then overrides what
    # we type), select whatever is there, and type the name with real
    # keystrokes. Whatever the dropdown suggests while typing is ignored.
    if not focus_control(field):
        # Fall back to the keyboard: focus Login name, then Shift+Tab back.
        login_field = find_text_field_by_label(parent_hwnd, "Login name:")
        click_window_center(login_field)
        time.sleep(0.2)
        press_key_combo(VK_SHIFT, VK_TAB)
        time.sleep(0.2)

    if not control_has_focus(field):
        raise RuntimeError(
            "Could not put the keyboard focus in the Database field, so the "
            "database name was not typed."
        )

    press_key(VK_HOME)
    press_key_combo(VK_SHIFT, VK_END)
    type_text(database_name)
    time.sleep(0.3)

    print(f"Typed database name '{database_name}' into the Database field.")


def find_database_combo(parent_hwnd, label):
    """Find the dropdown on the same row as the "Database:" label."""
    label_rect = get_window_rect(label)
    combos = []
    others = []

    for child in get_child_windows(parent_hwnd):
        if child == label or not user32.IsWindowVisible(child):
            continue

        rect = get_window_rect(child)
        same_row_distance = abs(vertical_center(rect) - vertical_center(label_rect))
        if same_row_distance > FIELD_ROW_TOLERANCE or rect[0] < label_rect[2]:
            continue

        class_name = get_class_name(child).lower()
        if "combo" in class_name:
            # Skip the edit/list parts inside a combo; we want the combo itself.
            parent = user32.GetParent(child)
            if parent and "combo" in get_class_name(parent).lower():
                continue
            combos.append((same_row_distance, rect[0], child))
        elif "button" not in class_name and "static" not in class_name:
            width = rect[2] - rect[0]
            height = rect[3] - rect[1]
            if width >= 100 and 14 <= height <= 35:
                others.append((same_row_distance, rect[0], child))

    candidates = combos or others
    if not candidates:
        return None

    return sorted(candidates, key=lambda item: (item[0], item[1]))[0][2]


def wait_for_login_window(process_id, timeout=30):
    end_time = time.time() + timeout

    while time.time() < end_time:
        window = find_login_window(process_id)
        if window:
            user32.ShowWindow(window, SW_RESTORE)
            user32.SetForegroundWindow(window)
            return window

        time.sleep(0.5)

    raise TimeoutError("Login window was not found")


def find_login_window(process_id):
    matches = []

    def callback(hwnd, lparam):
        if not user32.IsWindowVisible(hwnd):
            return True

        window_process_id = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(window_process_id))

        if window_process_id.value == process_id and "login" in get_window_text(hwnd).lower():
            matches.append(hwnd)
            return False

        return True

    user32.EnumWindows(EnumWindowsProc(callback), 0)
    return matches[0] if matches else None


def set_field_by_label(parent_hwnd, label_text, value, select_from_list=False):
    label = find_child_by_text(parent_hwnd, label_text)
    if not label:
        raise RuntimeError(f"Could not find label '{label_text}'")

    label_rect = get_window_rect(label)
    parent_rect = get_window_rect(parent_hwnd)
    candidates = []

    for child in get_child_windows(parent_hwnd):
        if not is_possible_input_field(child):
            continue

        rect = get_window_rect(child)
        same_row_distance = abs(vertical_center(rect) - vertical_center(label_rect))
        right_of_label = rect[0] > label_rect[2]
        in_input_area = rect[0] < parent_rect[0] + ((parent_rect[2] - parent_rect[0]) * 0.70)

        if same_row_distance <= FIELD_ROW_TOLERANCE and right_of_label and in_input_area:
            candidates.append((same_row_distance, rect[0], child))

    if not candidates:
        raise RuntimeError(
            f"Could not find input field for '{label_text}'. "
            f"Available controls: {describe_child_windows(parent_hwnd)}"
        )

    _, _, field = sorted(candidates, key=lambda item: (item[0], item[1]))[0]

    if select_from_list:
        select_combo_value(field, value)
    else:
        send_text(field, value)


def set_text_field_by_label(parent_hwnd, label_text, value):
    field = find_text_field_by_label(parent_hwnd, label_text)
    send_text(field, value)

    if label_text != "Password:" and get_window_text(field) != str(value):
        print(f"{label_text} field did not report the expected value after setting")


def find_text_field_by_label(parent_hwnd, label_text):
    label = find_child_by_text(parent_hwnd, label_text)
    if not label:
        raise RuntimeError(f"Could not find label '{label_text}'")

    label_rect = get_window_rect(label)
    candidates = []

    for child in get_child_windows(parent_hwnd):
        if not user32.IsWindowVisible(child):
            continue

        if "edit" not in get_class_name(child).lower():
            continue

        rect = get_window_rect(child)
        same_row_distance = abs(vertical_center(rect) - vertical_center(label_rect))
        right_of_label = rect[0] > label_rect[2]

        if same_row_distance <= FIELD_ROW_TOLERANCE and right_of_label:
            candidates.append((same_row_distance, rect[0], child))

    if not candidates:
        raise RuntimeError(
            f"Could not find text field for '{label_text}'. "
            f"Available controls: {describe_child_windows(parent_hwnd)}"
        )

    _, _, field = sorted(candidates, key=lambda item: (item[0], item[1]))[0]
    return field


def click_button(parent_hwnd, button_text):
    button = find_child_by_text(parent_hwnd, button_text)
    if not button:
        raise RuntimeError(f"Could not find button '{button_text}'")

    user32.SendMessageW(button, BM_CLICK, 0, 0)


def find_child_by_text(parent_hwnd, text):
    for child in get_child_windows(parent_hwnd):
        if normalize_control_text(get_window_text(child)) == normalize_control_text(text):
            return child

    return None


def get_child_windows(parent_hwnd):
    children = []

    def callback(hwnd, lparam):
        children.append(hwnd)
        return True

    user32.EnumChildWindows(parent_hwnd, EnumChildProc(callback), 0)
    return children


def is_possible_input_field(hwnd):
    class_name = get_class_name(hwnd).lower()
    text = get_window_text(hwnd)
    left, top, right, bottom = get_window_rect(hwnd)
    width = right - left
    height = bottom - top

    if "button" in class_name or "static" in class_name:
        return False

    if text in {"OK", "Cancel", "Windows Security", "Advanced"}:
        return False

    if text:
        return False

    if "edit" in class_name or "combobox" in class_name:
        return True

    return width >= 100 and 14 <= height <= 35


def send_text(hwnd, text):
    class_name = get_class_name(hwnd).lower()

    if "combobox" in class_name:
        send_combo_box_text(hwnd, text)
        return

    value = str(text)
    paste_text(hwnd, value)

    if get_window_text(hwnd) == value:
        return

    user32.SetFocus(hwnd)
    text_buffer = ctypes.create_unicode_buffer(value)
    user32.SetWindowTextW(hwnd, value)
    user32.SendMessageW(hwnd, WM_SETTEXT, 0, ctypes.addressof(text_buffer))


def send_combo_box_text(hwnd, text):
    value = str(text)
    text_buffer = ctypes.create_unicode_buffer(value)

    select_result = user32.SendMessageW(
        hwnd,
        CB_SELECTSTRING,
        -1,
        ctypes.addressof(text_buffer),
    )

    if select_result != -1:
        return

    edit_child = find_edit_child(hwnd)
    if edit_child:
        send_text(edit_child, value)
        return

    text_buffer = ctypes.create_unicode_buffer(value)
    user32.SetWindowTextW(hwnd, value)
    user32.SendMessageW(hwnd, WM_SETTEXT, 0, ctypes.addressof(text_buffer))


def select_combo_value(hwnd, text):
    value = str(text)
    text_buffer = ctypes.create_unicode_buffer(value)

    exact_index = user32.SendMessageW(
        hwnd,
        CB_FINDSTRINGEXACT,
        -1,
        ctypes.addressof(text_buffer),
    )

    if exact_index != -1:
        user32.SendMessageW(hwnd, CB_SETCURSEL, exact_index, 0)
        return True

    select_result = user32.SendMessageW(
        hwnd,
        CB_SELECTSTRING,
        -1,
        ctypes.addressof(text_buffer),
    )

    if select_result != -1:
        return True

    return False


def select_first_combo_item(hwnd):
    user32.SetFocus(hwnd)
    click_window_right_side(hwnd)
    user32.SendMessageW(hwnd, CB_SHOWDROPDOWN, True, 0)
    time.sleep(0.2)

    left, top, right, bottom = get_window_rect(hwnd)
    click_at(left + 90, bottom + 12)
    time.sleep(0.2)


def click_window_right_side(hwnd):
    left, top, right, bottom = get_window_rect(hwnd)
    x = right - 10
    y = (top + bottom) // 2

    click_at(x, y)


def click_at(x, y):
    user32.SetCursorPos(x, y)
    user32.mouse_event(0x0002, 0, 0, 0, 0)
    user32.mouse_event(0x0004, 0, 0, 0, 0)
    time.sleep(0.05)


def paste_text(hwnd, text):
    user32.SetFocus(hwnd)
    click_window_center(hwnd)
    time.sleep(0.1)
    set_clipboard_text(str(text))
    press_key_combo(0x11, 0x41)  # CTRL + A
    press_key_combo(0x11, 0x56)  # CTRL + V
    time.sleep(0.1)


def click_window_center(hwnd):
    left, top, right, bottom = get_window_rect(hwnd)
    click_at((left + right) // 2, (top + bottom) // 2)


def set_clipboard_text(text):
    data = text + "\0"
    bytes_count = len(data.encode("utf-16-le"))

    if not user32.OpenClipboard(None):
        raise RuntimeError("Could not open clipboard")

    try:
        user32.EmptyClipboard()
        handle = kernel32.GlobalAlloc(GMEM_MOVEABLE, bytes_count)
        if not handle:
            raise RuntimeError("Could not allocate clipboard memory")

        locked_memory = kernel32.GlobalLock(handle)
        if not locked_memory:
            raise RuntimeError("Could not lock clipboard memory")

        try:
            ctypes.memmove(locked_memory, data.encode("utf-16-le"), bytes_count)
        finally:
            kernel32.GlobalUnlock(handle)

        if not user32.SetClipboardData(CF_UNICODETEXT, handle):
            raise RuntimeError("Could not set clipboard data")
    finally:
        user32.CloseClipboard()


def focus_control(hwnd):
    """Give ``hwnd`` keyboard focus without clicking it. Returns True on success.

    SetFocus only works for windows of our own input thread, so attach to the
    target window's thread for the call.
    """
    root = user32.GetAncestor(hwnd, GA_ROOT) or hwnd
    target_thread = user32.GetWindowThreadProcessId(hwnd, None)
    own_thread = kernel32.GetCurrentThreadId()

    attached = bool(user32.AttachThreadInput(own_thread, target_thread, True))
    try:
        user32.ShowWindow(root, SW_RESTORE)
        user32.BringWindowToTop(root)
        user32.SetForegroundWindow(root)
        user32.SetFocus(hwnd)
    finally:
        if attached:
            user32.AttachThreadInput(own_thread, target_thread, False)

    time.sleep(0.2)
    return control_has_focus(hwnd)


def control_has_focus(hwnd):
    """True if the keyboard focus is on ``hwnd`` or a child of it (e.g. the
    text box inside a combo)."""
    info = GUITHREADINFO()
    info.cbSize = ctypes.sizeof(GUITHREADINFO)
    thread = user32.GetWindowThreadProcessId(hwnd, None)
    if not user32.GetGUIThreadInfo(thread, ctypes.byref(info)):
        return False

    focused = info.hwndFocus
    return bool(focused) and (focused == hwnd or bool(user32.IsChild(hwnd, focused)))


def type_text(text):
    """Type ``text`` with real keystrokes (Unicode, so '_' etc. need no Shift)."""
    for char in text:
        for flags in (KEYEVENTF_UNICODE, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP):
            event = INPUT(type=INPUT_KEYBOARD)
            event.u.ki = KEYBDINPUT(0, ord(char), flags, 0, 0)
            user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(INPUT))
        time.sleep(0.03)


def press_key(virtual_key):
    user32.keybd_event(virtual_key, 0, 0, 0)
    time.sleep(0.05)
    user32.keybd_event(virtual_key, 0, 0x0002, 0)
    time.sleep(0.05)


def press_key_combo(modifier_key, key):
    user32.keybd_event(modifier_key, 0, 0, 0)
    time.sleep(0.05)
    user32.keybd_event(key, 0, 0, 0)
    time.sleep(0.05)
    user32.keybd_event(key, 0, 0x0002, 0)
    time.sleep(0.05)
    user32.keybd_event(modifier_key, 0, 0x0002, 0)
    time.sleep(0.05)


def find_edit_child(parent_hwnd):
    for child in get_child_windows(parent_hwnd):
        if "edit" in get_class_name(child).lower():
            return child

    return None


def describe_child_windows(parent_hwnd):
    descriptions = []

    for child in get_child_windows(parent_hwnd):
        class_name = get_class_name(child)
        text = get_window_text(child)
        rect = get_window_rect(child)
        descriptions.append(f"{class_name!r} text={text!r} rect={rect}")

    return "; ".join(descriptions)


def get_window_text(hwnd):
    length = user32.GetWindowTextLengthW(hwnd)
    buffer = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buffer, length + 1)
    return buffer.value


def get_class_name(hwnd):
    buffer = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, buffer, 256)
    return buffer.value


def get_window_rect(hwnd):
    rect = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    return rect.left, rect.top, rect.right, rect.bottom


def vertical_center(rect):
    return (rect[1] + rect[3]) // 2


def normalize_control_text(text):
    return text.replace("&", "")
