import argparse
import ctypes
import re
import sys
import time
from ctypes import wintypes

import pyautogui
import pygetwindow as gw


def console_colors() -> tuple[str, str, str, str]:
    if not sys.stdout.isatty():
        return "", "", "", ""

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetStdHandle.argtypes = [wintypes.DWORD]
    kernel32.GetStdHandle.restype = wintypes.HANDLE
    kernel32.GetConsoleMode.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    kernel32.GetConsoleMode.restype = wintypes.BOOL
    kernel32.SetConsoleMode.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel32.SetConsoleMode.restype = wintypes.BOOL

    handle = kernel32.GetStdHandle(-11)
    mode = wintypes.DWORD()
    if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)) or not kernel32.SetConsoleMode(
        handle, mode.value | 0x0004
    ):
        print(f"Warning: could not enable console colors: {ctypes.WinError(ctypes.get_last_error())}",
              file=sys.stderr)
        return "", "", "", ""

    return "\033[37m", "\033[38;2;128;255;128m", "\033[31m", "\033[0m"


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
    white, green, red, reset = console_colors()
    version = time.strftime("%Y-%m-%d")

    print(f"{white}{'=' * 60}{reset}")
    print(f"{white}Version: {version}{reset}")
    print(f"{white}Monitoring window title template: {target_title!r}{reset}")
    print(f"{white}Also monitoring window title: 'J-Flash Lite Info'{reset}")
    print(f'{white}Note: "..." matches any text.{reset}')
    print(f"{white}Polling interval: {interval:g} second(s){reset}")
    print(f"{white}Press Ctrl+C to stop.{reset}")
    print(f"{white}{'=' * 60}{reset}")

    while True:
        spinner = spinner_chars[spinner_index]
        spinner_index = (spinner_index + 1) % len(spinner_chars)
        print(
            f"{white}[{spinner} {time.strftime('%H:%M:%S')}] Detecting...{reset}",
            end="\r",
            flush=True,
        )

        try:
            windows = gw.getAllWindows()
        except Exception as exc:
            print(f"\n{red}Unable to enumerate windows: {exc}{reset}")
            time.sleep(interval)
            continue

        for window in windows:
            title = window.title or ""
            if not any(pattern.fullmatch(title) for pattern in title_patterns):
                continue

            print(f"\n{white}[{time.strftime('%H:%M:%S')}] Detected: {title!r}{reset}")

            try:
                window.close()
                closed_count += 1
                print(
                    f"{white}[{time.strftime('%H:%M:%S')}] Close requested. "
                    f"Total handled: {green}{closed_count}{reset}"
                )
                print(f"{white}{'-' * 43}{reset}")
            except Exception as exc:
                print(f"{red}Could not close window gracefully: {exc}{reset}")

                if use_enter_fallback:
                    try:
                        window.activate()
                        pyautogui.press("enter")
                        closed_count += 1
                        print(
                            f"{white}Fallback Enter key sent. "
                            f"Total handled: {green}{closed_count}{reset}"
                        )
                    except Exception as fallback_exc:
                        print(f"{red}Fallback also failed: {fallback_exc}{reset}")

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
        main()
    except KeyboardInterrupt:
        print("\nMonitoring stopped by user.")
