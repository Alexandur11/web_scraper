# web_scraper

A small Selenium helper for browser automation and web scraping. The `Scraper`
class manages a Chrome WebDriver, waits for elements, and provides common
actions such as clicking, entering text, reading text, following links, and
randomized delays.

## Features

- Chrome and Chromium support through Selenium Manager
- Headless mode enabled by default
- Configurable window size, page-load wait timeout, and initial URL
- Bulgarian and English browser locale preferences
- Automatic download handling for a specified directory
- Context-manager support to ensure Chrome is closed
- Wait helpers with clearer timeout errors
- JavaScript fallback when an element is obscured
- Randomized sleep intervals for human-like timing

## Requirements

- Python 3.14 or newer (declared in `pyproject.toml`)
- Google Chrome or Chromium
- Selenium 4.48.0

ChromeDriver is normally resolved automatically by Selenium Manager.

## Installation

This project uses a standard `pyproject.toml` dependency configuration:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install selenium==4.48.0
```

With [uv](https://docs.astral.sh/uv/) installed:

```bash
uv sync
```

## Basic usage

```python
from scraper import Scraper

with Scraper(
    url="https://example.com",
    headless=True,
    timeout=15,
) as scraper:
    heading = scraper.get_text_from_element("//h1")
    print(heading)

    scraper.random_sleep(1, 3)
    scraper.click_element("//a[@id='continue']")
```

Close the browser explicitly when not using the context-manager form:

```python
scraper = Scraper(url="https://example.com")
try:
    scraper.click_element("//button[@id='accept']")
finally:
    scraper.close()
```

## Constructor options

```python
Scraper(
    window_size=(1920, 1080),
    headless=True,
    timeout=10,
    url=None,
    download_dir=None,
)
```

| Option | Default | Description |
| --- | --- | --- |
| `window_size` | `(1920, 1080)` | Browser window dimensions in pixels |
| `headless` | `True` | Runs Chrome in headless mode when enabled |
| `timeout` | `10` | Maximum seconds to wait for an element |
| `url` | `None` | Optional page to open during initialization |
| `download_dir` | `None` | Directory in which Chrome should save downloads |

## API

All element selectors in this module are XPath expressions.

### `get_link(xpath)`

Waits for an element to become visible and returns its `href` attribute.

```python
next_page = scraper.get_link("//a[@rel='next']")
```

### `click_element(xpath)`

Scrolls an element into view and clicks it. If another element intercepts the
normal click, the method retries with JavaScript.

```python
scraper.click_element("//button[@type='submit']")
```

### `input_data(data, xpath)`

Clears and types text into an input or textarea. For file inputs, Selenium
uses `send_keys` directly so the value can point to a local file.

```python
scraper.input_data("Example", "//input[@name='query']")
scraper.input_data("/tmp/report.pdf", "//input[@type='file']")
```

### `get_text_from_element(xpath)`

Waits for the element's text to become visible and returns it with surrounding
whitespace removed.

```python
title = scraper.get_text_from_element("//h1")
```

### `random_sleep(minimum, maximum)`

Sleeps for a random duration between the supplied bounds.

```python
scraper.random_sleep(0.5, 1.5)
```

### `close()`

Quits Chrome and its WebDriver process. The context manager calls this
method automatically.

## Download example

Pass an existing or not-yet-existing download directory as a path or string.
The directory is resolved to an absolute path before it is configured.

```python
with Scraper(
    url="https://example.com/files",
    download_dir="./downloads",
) as scraper:
    scraper.click_element("//a[text()='Download ZIP']")
```

Chrome is configured to replace an existing downloaded file instead of adding
a numeric suffix such as `data (1).zip`.

## Project structure

```text
.
├── scraper.py       # Scraper browser automation helper
├── pyproject.toml   # Python and dependency configuration
└── README.md        # Project documentation
```
