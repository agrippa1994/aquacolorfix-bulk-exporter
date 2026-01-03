import subprocess
from AppKit import NSRunningApplication
from ApplicationServices import (
    AXIsProcessTrustedWithOptions,
    AXUIElementCreateApplication,
    AXUIElementCopyAttributeValue,
    AXUIElementCopyActionNames,
    AXUIElementPerformAction,
    kAXWindowsAttribute,
    kAXChildrenAttribute,
    kAXRoleAttribute,
    kAXTitleAttribute,
    kAXDescriptionAttribute,
    kAXHelpAttribute,
    kAXIdentifierAttribute,
    kAXValueAttribute,
    kAXPressAction,
)

BUNDLE_ID = "com.aquacolorfix.AquaColorFix"
TARGET = "arrow.forward"
MAX_DEPTH = 14
MAX_NODES = 30000

def ax_copy_attr(elem, attr):
    err, value = AXUIElementCopyAttributeValue(elem, attr, None)
    return err, value

def ax_attr(elem, attr):
    err, value = ax_copy_attr(elem, attr)
    return value if err == 0 else None

def ax_actions(elem):
    err, actions = AXUIElementCopyActionNames(elem, None)
    return list(actions) if err == 0 and actions else []

CANDIDATE_ATTRS = [
    kAXTitleAttribute,
    kAXDescriptionAttribute,
    kAXHelpAttribute,
    kAXIdentifierAttribute,
    kAXValueAttribute,
]

def matches(elem):
    for a in CANDIDATE_ATTRS:
        v = ax_attr(elem, a)
        if isinstance(v, str) and v == TARGET:
            return True
    return False

def walk(elem, matches = matches, depth=0, counter=None):
    if counter is None:
        counter = {"n": 0}
    counter["n"] += 1
    if counter["n"] > MAX_NODES or depth > MAX_DEPTH:
        return None

    if matches(elem):
        return elem

    children = ax_attr(elem, kAXChildrenAttribute)
    if children:
        for c in list(children):
            hit = walk(c, matches, depth + 1, counter)
            if hit:
                return hit
    return None

def get_window():
    trusted = AXIsProcessTrustedWithOptions({"AXTrustedCheckOptionPrompt": True})
    if not trusted:
        raise RuntimeError("Accessibility permission not granted to your Python runner.")

    # subprocess.run(["osascript", "-e", 'tell application "AquaColorFix" to activate'], check=True)

    apps = NSRunningApplication.runningApplicationsWithBundleIdentifier_(BUNDLE_ID)
    if not apps:
        raise RuntimeError("App not running or bundle id wrong.")
    app = apps[0]

    app_elem = AXUIElementCreateApplication(app.processIdentifier())

    err_w, windows = ax_copy_attr(app_elem, kAXWindowsAttribute)
    windows = list(windows) if windows else []
    if err_w != 0 or not windows:
        raise RuntimeError(f"No AX windows returned (err={err_w}, count={len(windows)}).")

    return windows[0]

def main():
    trusted = AXIsProcessTrustedWithOptions({"AXTrustedCheckOptionPrompt": True})
    if not trusted:
        raise RuntimeError("Accessibility permission not granted to your Python runner.")

    # subprocess.run(["osascript", "-e", 'tell application "AquaColorFix" to activate'], check=True)

    apps = NSRunningApplication.runningApplicationsWithBundleIdentifier_(BUNDLE_ID)
    if not apps:
        raise RuntimeError("App not running or bundle id wrong.")
    app = apps[0]

    app_elem = AXUIElementCreateApplication(app.processIdentifier())

    err_w, windows = ax_copy_attr(app_elem, kAXWindowsAttribute)
    windows = list(windows) if windows else []
    if err_w != 0 or not windows:
        raise RuntimeError(f"No AX windows returned (err={err_w}, count={len(windows)}).")

    for w in windows:
        hit = walk(w)
        if hit:
            actions = ax_actions(hit)
            role = ax_attr(hit, kAXRoleAttribute)
            print("Found role:", role, "actions:", actions)

            if kAXPressAction in actions:
                AXUIElementPerformAction(hit, kAXPressAction)
                print("Pressed.")
                return

            raise RuntimeError("Found element but it does not support AXPress. Use the listed action instead.")

    raise RuntimeError("Element not found under any window.")

if __name__ == "__main__":
    main()
