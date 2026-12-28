"""Line icons of the look, 24 x 24, drawn for this site. svg(name) puts one into a page (no extra request)."""
PATHS = {
    "map": '<path d="M12 21s-6.5-6.2-6.5-11.2a6.5 6.5 0 1 1 13 0C18.5 14.8 12 21 12 21z"/><circle cx="12" cy="9.8" r="2.3"/>',
    "book": '<path d="M12 6.5C10 5 7 4.5 3.5 4.5v13.5c3.5 0 6.5.5 8.5 2 2-1.5 5-2 8.5-2V4.5C17 4.5 14 5 12 6.5zM12 6.5V20"/>',
    "news": '<path d="M4 5h13v14H6a2 2 0 0 1-2-2zM17 9h3v8a2 2 0 0 1-2 2M7 9h7M7 12.5h7M7 16h4"/>',
    "gear": '<path d="M8 8h8c3 0 5 2.5 5 6.5 0 2-1 3-2.2 3-1.8 0-2.3-2.5-4-2.5H9.2c-1.7 0-2.2 2.5-4 2.5C4 17.5 3 16.5 3 14.5 3 10.5 5 8 8 8zM8 10.5v3M6.5 12h3M16 11.2v.1M17.8 13v.1"/>',
    "gift": '<path d="M4 11h16v9H4zM3 7.5h18V11H3zM12 7.5V20M12 7.5C9 7.5 7 6.5 7 5s3-2 5 2.5C14 3 17 3.5 17 5s-2 2.5-5 2.5z"/>',
    "moon": '<path d="M19.5 14.5A8 8 0 0 1 9.5 4.5a8 8 0 1 0 10 10z"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/>',
    "gym": '<path d="M6 7v10M18 7v10M3 10v4M21 10v4M6 12h12"/>',
    "x": '<path d="M6 6l12 12M18 6L6 18"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "play": '<path d="M7 4.5v15l12-7.5z"/>',
    "wrench": '<path d="M14.5 5.5a4.5 4.5 0 0 0-5.5 5.7L4 16.2 7.8 20l5-5a4.5 4.5 0 0 0 5.7-5.5L15.7 12 12 8.3z"/>',
    "money": '<path d="M3 7h18v10H3z"/><circle cx="12" cy="12" r="2.6"/><path d="M6 10v4M18 10v4"/>',
    "star": '<path d="M12 4l2.4 5.2 5.6.7-4.1 3.9 1.1 5.6L12 16.6l-5 2.8 1.1-5.6L4 9.9l5.6-.7z"/>',
    "check": '<path d="M4.5 12.5l5 5L19.5 7"/>',
    "screen": '<path d="M3 5h18v11H3zM9 20h6M12 16v4"/>',
    "archive": '<path d="M3.5 5h17v4h-17zM5 9v10h14V9M10 13h4"/>',
    "help": '<circle cx="12" cy="12" r="8.5"/><path d="M9.5 9.7a2.5 2.5 0 1 1 3.6 2.2c-.8.4-1.1.9-1.1 1.8M12 16.5v.1"/>',
    "home": '<path d="M4 11l8-6.5 8 6.5M6 10v9.5h12V10M10 19.5V14h4v5.5"/>',
    "bag": '<path d="M6 8.5h12L17 20H7zM9 8.5a3 3 0 0 1 6 0"/>',
    "globe": '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c5 5 5 12 0 17M12 3.5c-5 5-5 12 0 17"/>',
    "lock": '<path d="M5 11h14v9H5zM8 11V8a4 4 0 0 1 8 0v3"/>',
    "bars": '<path d="M4 20h16M7 20v-6m5 6V9m5 11V4"/>',
    "target": '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4"/><path d="M12 12v.1"/>',
    "headset": '<path d="M4.5 15v-3a7.5 7.5 0 0 1 15 0v3M4.5 13.5h3v6h-3zM16.5 13.5h3v6h-3z"/>',
    "box": '<path d="M4 8l8-4 8 4v8.5l-8 4-8-4zM4 8l8 4 8-4M12 12v8.5"/>',
    "tag": '<path d="M4 4.5h7.5l8.5 8.5-7 7L4 11.5zM8 8.5v.1"/>',
    "storage": '<path d="M4 7h16v10H4zM7.5 14h5M16.5 14v.1"/>',
    "people": '<circle cx="9" cy="8" r="3.5"/><path d="M3 20c0-4 2.5-6 6-6s6 2 6 6M16 5a3.5 3.5 0 0 1 0 6.5M18 14.5c2 .8 3 2.7 3 5.5"/>',
}


def svg(name, cls="i"):   # size and stroke also as attributes: without its styles (offline, an old copy) a page isn't one big black icon
    return f'<svg class="{cls}" width="24" height="24" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">{PATHS[name]}</svg>'
