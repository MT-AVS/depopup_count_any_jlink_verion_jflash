import argparse
import ctypes
import os
import re
import time
from ctypes import wintypes

import pyautogui
import pygetwindow as gw


def set_console_window(x: int, y: int, width: int, height: int) -> None:
    """Set the console window position and size in screen pixels."""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    user32 = ctypes.WinDLL("user32", use_last_error=True)

    get_console_window = kernel32.GetConsoleWindow
    get_console_window.restype = wintypes.HWND
    get_console_window.argtypes = []

    set_window_pos = user32.SetWindowPos
    set_window_pos.restype = wintypes.BOOL
    set_window_pos.argtypes = [
        wintypes.HWND,
        wintypes.HWND,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.UINT,
    ]

    hwnd = get_console_window()
    if not hwnd:
        raise OSError("Could not find the console window")

    flags = 0x0004 | 0x0010  # SWP_NOZORDER | SWP_NOACTIVATE
    if not set_window_pos(hwnd, None, x, y, width, height, flags):
        raise ctypes.WinError(ctypes.get_last_error())


def title_template_to_regex(title_template: str) -> re.Pattern:
    """
    Convert a title template into a regular expression.

    The literal sequence "..." acts as a wildcard matching any text,
    including an empty string. All other characters are treated literally.
    Matching is case-insensitive and applies to the entire window title.
    """
    escaped = re.escape(title_template)
    regex_text = escaped.replace(r"\.\.\.", ".*")
    return re.compile(rf"\A{regex_text}\Z", re.IGNORECASE)


def close_popup(
    target_title: str,
    interval: float = 2.0,
    use_enter_fallback: bool = True,
) -> None:
    """Monitor the configured title template and the J-Flash Lite info window."""
    title_patterns = (
        title_template_to_regex(target_title),
        title_template_to_regex("J-Flash Lite Info"),
    )
    closed_count = 0
    spinner_chars = ["|", "/", "-", "\\"]
    spinner_index = 0

    print("=" * 60)
    print(f"Monitoring window title template: {target_title!r}")
    print("Also monitoring window title: 'J-Flash Lite Info'")
    print('Note: "..." matches any text.')
    print(f"Polling interval: {interval:g} second(s)")
    print("Press Ctrl+C to stop.")
    print("=" * 60)

    while True:
        spinner = spinner_chars[spinner_index]
        spinner_index = (spinner_index + 1) % len(spinner_chars)
        print(
            f"[{spinner} {time.strftime('%H:%M:%S')}] Detecting...",
            end="\r",
            flush=True,
        )

        try:
            windows = gw.getAllWindows()
        except Exception as exc:
            print(f"\nUnable to enumerate windows: {exc}")
            time.sleep(interval)
            continue

        for window in windows:
            title = window.title or ""
            if not any(pattern.fullmatch(title) for pattern in title_patterns):
                continue

            print(f"\n[{time.strftime('%H:%M:%S')}] Detected: {title!r}")

            try:
                window.close()
                closed_count += 1
                print(
                    f"[{time.strftime('%H:%M:%S')}] Close requested. "
                    f"Total handled: {closed_count}"
                )
            except Exception as exc:
                print(f"Could not close window gracefully: {exc}")

                if use_enter_fallback:
                    try:
                        window.activate()
                        pyautogui.press("enter")
                        closed_count += 1
                        print(
                            "Fallback Enter key sent. "
                            f"Total handled: {closed_count}"
                        )
                    except Exception as fallback_exc:
                        print(f"Fallback also failed: {fallback_exc}")

        time.sleep(interval)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            'Close pop-up windows whose title matches a template. '
            'Also close "J-Flash Lite Info" windows. '
            'The sequence "..." matches any text.'
        )
    )
    parser.add_argument(
        "--title",
        default="J-Link ... Warning",
        help=(
            'Window title template to match (default: "J-Link ... Warning"). '
            'The literal sequence "..." matches any text.'
        ),
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=2.0,
        help="Polling interval in seconds (default: 2.0)",
    )
    parser.add_argument(
        "--no-fallback",
        action="store_true",
        help="Do not send Enter if window.close() fails",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.interval <= 0:
        raise SystemExit("--interval must be greater than 0")

    close_popup(
        target_title=args.title,
        interval=args.interval,
        use_enter_fallback=not args.no_fallback,
    )


if __name__ == "__main__":
    try:
        os.system("mode con cols=60 lines=40")
        set_console_window(x=100, y=100, width=1000, height=700)
        main()
    except KeyboardInterrupt:
        print("\nMonitoring stopped by user.")
