PRD: KSound-Monitor System Tray Agent

Note: This document is the original product brief. The current implementation uses
`pactl subscribe` for event monitoring and `QSystemTrayIcon` for tray integration,
which is simpler than the initial D-Bus and KStatusNotifierItem direction below.

This Product Requirements Document (PRD) outlines the development of
"KSound-Monitor," a lightweight system tray application for KDE Plasma (2026) that dynamically updates its icon based on the active audio output device and provides a toggle menu.

# 1. Product Overview
Goal: Build a KDE Plasma system tray application that monitors the system’s default audio output (sink) and changes the tray icon to reflect the hardware type (e.g., Headphones vs. Speakers).
Target Platform: KDE Plasma 6.x (Wayland/X11).
Core Stack: Python 3.12+, PySide6 (for UI/Tray), dbus-python (for event listening), and PipeWire/PulseAudio (audio backend).
# 2. User Stories

    Visual Feedback: As a user, I want to glance at my system tray to know if my audio is routed to my headphones or speakers.
    Manual Control: As a user, I want to right-click the icon to manually switch output devices.
    Automatic Updates: As a user, I want the icon to update instantly when I plug in or unplug a device.

# 3. Technical Requirements
## 3.1 Device Detection Logic
The agent must interface with the audio server (PipeWire/PulseAudio) via D-Bus to avoid high-CPU polling.

    Signal to Monitor: org.pulseaudio.Server on the Session Bus.
    Event: NewDefaultSink or SinkChanged.
    Fallback: If D-Bus signals fail, use subprocess to run pactl get-default-sink every 5 seconds.

## 3.2 Icon Mapping Profile
The application must map device strings to specific Breeze (KDE) icon names:

    *headphone* -> audio-headphones
    *speaker* -> audio-speakers
    *hdmi* or *display* -> video-display
    *bluetooth* -> network-wireless-bluetooth
    Default -> audio-volume-medium

## 3.3 System Tray Implementation

    Standard: Use KStatusNotifierItem (via PySide6/Qt6) to ensure the icon respects Plasma’s theme scaling and styling.
    Context Menu: Must contain:
        List of available output devices (clickable to switch).
        Separator.
        "Quit" option.

# 4. Functional Specifications
## Phase 1: The Monitor (Backend)

    Initialize a D-Bus connection.
    Define a function get_current_device_type() that parses the output of pactl.
    Emit a Python Signal whenever the device name changes.

## Phase 2: The Tray Icon (Frontend)

    Create a QSystemTrayIcon instance.
    Connect the Backend Signal to a update_icon() function.
    Use QIcon.fromTheme() to pull native KDE icons for a seamless look.

## Phase 3: The Switcher (Interaction)

    On right-click, run pactl list short sinks to populate the menu.
    On selecting a menu item, execute pactl set-default-sink [DeviceName].

## 5. Non-Functional Requirements

    Performance: Memory usage must remain below 50MB RAM.
    Integration: Must support KDE Plasma 6's accent colors and transparency.
    Robustness: If PipeWire restarts, the agent must automatically reconnect to the D-Bus.

## 6. Development Instructions for the LLM Agent

    “Write a Python script using PySide6. Create a class AudioMonitor that uses dbus to watch for audio sink changes. Connect this to a QSystemTrayIcon. Use pactl for all audio queries and switching. Ensure the icon updates dynamically without restarting the app.”

## 7. Useful Links for Implementation

    KDE API Documentation (KStatusNotifierItem)
    PySide6 System Tray Example
    PipeWire D-Bus Interface Info
