#!/usr/bin/env python3
"""
Script to find the next upcoming Skidskytte or Längdskidor event from tvmatchen.nu
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import sys


def fetch_events_for_date(date_str=None):
    """
    Fetch events from tvmatchen.nu for a specific date.
    If date_str is None, fetches today's events.
    """
    if date_str:
        url = f"https://www.tvmatchen.nu/skidor/date/{date_str}"
    else:
        url = "https://www.tvmatchen.nu/skidor"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"Error fetching {url}: {e}", file=sys.stderr)
        return None


def parse_events(html_content):
    """
    Parse HTML content and extract Skidskytte or Längdskidor events.
    Returns a list of events with their time, title, and league.
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    events = []

    # Find all event containers
    event_containers = soup.find_all('div', class_='event-rt')

    for event_container in event_containers:
        # Extract league to check if it's one of our target sports
        league_elem = event_container.find('div', class_='match-details-rt__league')
        if not league_elem:
            continue

        league = league_elem.get_text(strip=True)

        # Filter for Skidskytte or Längdskidor
        if 'Skidskytte' not in league and 'Längdskidor' not in league:
            continue

        # Extract time
        time_elem = event_container.find('time')
        if not time_elem:
            continue
        time_str = time_elem.get_text(strip=True)

        # Extract title
        participants_div = event_container.find('div', class_='match-details-rt-participants')
        if not participants_div:
            continue

        # The title is in a div within the participants section
        title_div = participants_div.find('div')
        if not title_div:
            continue
        title = title_div.get_text(strip=True)

        events.append({
            'time': time_str,
            'title': title,
            'league': league
        })

    return events


def find_next_event():
    """
    Find the next upcoming Skidskytte or Längdskidor event.
    """
    today = datetime.now().date()
    current_time = datetime.now().time()

    # Check today and the next 7 days
    for day_offset in range(8):
        check_date = today + timedelta(days=day_offset)

        # Determine URL parameter
        if day_offset == 0:
            date_param = None  # Today
        elif day_offset == 1:
            date_param = "imorgon"  # Tomorrow
        else:
            date_param = check_date.strftime('%Y-%m-%d')

        html = fetch_events_for_date(date_param)
        if not html:
            continue

        events = parse_events(html)

        # Find the first valid event
        for event in events:
            # For today, check if event is in the future
            if day_offset == 0:
                try:
                    event_time = datetime.strptime(event['time'], '%H:%M').time()
                    if event_time <= current_time:
                        continue  # Skip past events
                except ValueError:
                    pass

            # Format output based on the day
            if day_offset == 0:
                # Today - just time and title
                return f"{event['time']}, {event['title']} {event['league']}"
            elif day_offset == 1:
                # Tomorrow
                return f"Tomorrow, {event['time']}, {event['title']} {event['league']}"
            else:
                # Other dates - use date name
                date_str = check_date.strftime('%A')  # Day name (e.g., "Wednesday")
                return f"{date_str}, {event['time']}, {event['title']} {event['league']}"

    return "No upcoming events found"


if __name__ == '__main__':
    result = find_next_event()
    print(result)
