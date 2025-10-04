#!/usr/bin/env python3
"""
jarvish.py — Simple JARVISH-like assistant that checks things using Wikipedia.

Usage:
    $ python jarvish.py
    jarvish> python
    jarvish> who is alan turing
    jarvish> check quantum mechanics
    jarvish> exit
"""

import wikipedia
import sys
import textwrap

# Configure wikipedia language if you want e.g. 'en', 'hi', 'fr' ...
wikipedia.set_lang("en")

WELCOME = """
JARVISH — Wikipedia helper
Type anything to search (e.g. "who is alan turing", "quantum mechanics", "check python").
Commands:
  help     Show this help
  exit     Quit the program
"""

def print_wrapped(text, width=78):
    print(textwrap.fill(text, width=width))

def fetch_summary(query, sentences=3):
    """Return (title, summary, url) or raise exceptions from wikipedia lib."""
    # Try search first — this helps with partial queries
    search_results = wikipedia.search(query)
    if not search_results:
        raise LookupError(f"No results found for: '{query}'")

    # Prefer the top search result
    top_title = search_results[0]
    try:
        page = wikipedia.page(top_title, auto_suggest=False)
    except wikipedia.DisambiguationError as e:
        # Re-raise but provide options
        raise wikipedia.DisambiguationError(title=top_title, options=e.options)
    except Exception:
        # fallback: try Wikipedia summary directly (may raise)
        summary = wikipedia.summary(top_title, sentences=sentences, auto_suggest=False)
        url = f"https://en.wikipedia.org/wiki/{top_title.replace(' ', '_')}"
        return top_title, summary, url

    summary = page.summary if page.summary else wikipedia.summary(top_title, sentences=sentences)
    return page.title, summary, page.url

def handle_disambiguation(options):
    """Ask user to pick one of the options from a disambiguation list."""
    print("Multiple possible pages found. Pick a number (or 0 to cancel):")
    for i, opt in enumerate(options[:20], start=1):
        print(f"  {i}. {opt}")
    if len(options) > 20:
        print(f"  ... and {len(options)-20} more")
    while True:
        choice = input("Choose (number) > ").strip()
        if not choice.isdigit():
            print("Please enter a number.")
            continue
        choice = int(choice)
        if choice == 0:
            return None
        if 1 <= choice <= min(len(options), 20):
            return options[choice-1]
        print("Number out of range — try again.")

def jarvish_loop():
    print(WELCOME)
    while True:
        try:
            query = input("jarvish> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nBye 👋")
            return

        if not query:
            continue
        if query.lower() in ("exit", "quit", "bye"):
            print("Goodbye — happy hacking! 🚀")
            return
        if query.lower() in ("help", "h", "?"):
            print(WELCOME)
            continue

        # Some simple command parsing: allow "check ..." or free text search
        if query.lower().startswith("check "):
            query_text = query[6:].strip()
        else:
            query_text = query

        # Optional: allow "who is ..." style to feel more natural
        try:
            title, summary, url = fetch_summary(query_text, sentences=4)
        except wikipedia.DisambiguationError as e:
            choice = handle_disambiguation(e.options)
            if not choice:
                print("Cancelled selection.")
                continue
            try:
                title, summary, url = fetch_summary(choice, sentences=4)
            except Exception as ex:
                print(f"Error retrieving page for '{choice}': {ex}")
                continue
        except LookupError as le:
            print(le)
            continue
        except Exception as ex:
            print(f"Couldn't fetch data: {ex}")
            continue

        print("\n---")
        print(f"Title: {title}")
        print(f"URL  : {url}\n")
        print_wrapped(summary)
        print("---")

        # After showing the summary, ask if the user wants more details
        while True:
            follow = input("Options: [m]ore, [n]ew query, [o]pen url, [e]xit > ").strip().lower()
            if follow in ("m", "more"):
                try:
                    page = wikipedia.page(title, auto_suggest=False)
                    # Print the beginning of the page content (first ~800 chars)
                    content_preview = page.content[:2000].strip()
                    print("\n--- Full Page Preview ---")
                    print_wrapped(content_preview)
                    print("... (truncated)\n---")
                except Exception as ex:
                    print(f"Error fetching full page: {ex}")
                continue  # let user choose next option
            if follow in ("n", "new", ""):
                break  # go back to jarvish prompt
            if follow in ("o", "open"):
                print(f"Open this URL in your browser: {url}")
                # We won't call webbrowser.open automatically — keeping it manual.
                continue
            if follow in ("e", "exit", "quit"):
                print("Goodbye — happy hacking! 🚀")
                return
            print("Unknown option — choose 'm', 'n', 'o', or 'e'.")

if __name__ == "__main__":
    jarvish_loop()
