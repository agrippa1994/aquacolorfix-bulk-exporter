import aquacolorfix
from AppKit import NSRunningApplication
from ApplicationServices import (
    AXIsProcessTrustedWithOptions,
    AXUIElementCreateApplication,
    AXUIElementCopyAttributeValue,
    AXUIElementCopyActionNames,
    AXUIElementPerformAction,
    kAXWindowsAttribute,
    kAXChildrenAttribute,
    kAXLabelValueAttribute,
    kAXRoleAttribute,
    kAXTitleAttribute,
    kAXDescriptionAttribute,
    kAXHelpAttribute,
    kAXIdentifierAttribute,
    kAXValueAttribute,
    kAXPressAction,
    kAXEnabledAttribute
)

import time

def match_forward_button(elem):
  return aquacolorfix.ax_attr(elem, kAXIdentifierAttribute) == "arrow.forward"


def match_previous_button(elem):
  return aquacolorfix.ax_attr(elem, kAXIdentifierAttribute) == "arrow.backward"

def match_edit(elem):
  return aquacolorfix.ax_attr(elem, kAXIdentifierAttribute) == "wand.and.stars"

def match_export(elem):
  return aquacolorfix.ax_attr(elem, kAXHelpAttribute) == "Save"

class Progress:
  def __init__(self, w):
    self.w = w

  def value(self):
    element = self._get_progress_element()
    if element:
      return aquacolorfix.ax_attr(element, "AXValue")
    return None

  def is_visible(self):
    return self.value() is not None

  def _get_progress_element(self):
    return aquacolorfix.walk(self.w, self.match_progress)

  def match_progress(self, elem):
    text = aquacolorfix.ax_attr(elem, "AXRole")
    if text is not None and isinstance(text, str):
      return text.endswith("%")

class Button:
  def __init__(self, w, identifier, value):
    self.w = w
    self.identifier = identifier
    self.value = value

  def _get_element(self):
    def match(elem):
      return aquacolorfix.ax_attr(elem, self.identifier) == self.value

    return aquacolorfix.walk(self.w, match)

  def is_visible(self):
    return self._get_element() is not None

  def click(self):
    element = self._get_element()
    if element:
      AXUIElementPerformAction(element, kAXPressAction)

def wait_until(func):
  while True:
    if func():
      return
    time.sleep(0.05)

def main():
  window = aquacolorfix.get_window()

  next_button = Button(window, kAXIdentifierAttribute, "arrow.forward")
  edit_button = Button(window, kAXIdentifierAttribute, "wand.and.stars")
  export_button = Button(window, kAXHelpAttribute, "Save")
  presets_button = Button(window, kAXDescriptionAttribute, "Presets")
  save_to_disk_button = Button(window, kAXIdentifierAttribute, "OKButton")
  progress = Progress(window)

  # print(presets_button.is_visible())

  index = 1
  while True:
    print(f"Start editing of video {index} ...")
    edit_button.click()

    wait_until(lambda: presets_button.is_visible() == True)
    print(f"Video editing ({index}) started, starting export ...")
    export_button.click()

    wait_until(lambda: save_to_disk_button.is_visible() == True)
    save_to_disk_button.click()
    print(f"Video export ({index}) done, saving to disk ...")

    time.sleep(5)

    if not next_button.is_visible():
      break

    next_button.click()
    index+=1

  print("Done")

  # print(progress.value())
  # print(next_button.is_visible())
  # hit = aquacolorfix.walk(window, match_progress)
  # if hit:
  #   actions = aquacolorfix.ax_actions(hit)
  #   role = aquacolorfix.ax_attr(hit, kAXRoleAttribute)
  #   print("Found role:", role, "actions:", actions)
  #   print(f"enabled: {aquacolorfix.ax_attr(hit, kAXEnabledAttribute)}")
  #   # AXUIElementPerformAction(hit, kAXPressAction)


if __name__ == "__main__":
    main()