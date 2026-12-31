"""Shared authentication and JavaScript runtime options for the CLI scripts."""

import argparse
from pathlib import Path
import shutil
import sys

from yt_dlp.cookies import SUPPORTED_BROWSERS


def runtime_spec(value):
    name, separator, path = value.partition(':')
    if name not in {'deno', 'node', 'quickjs'} or (separator and not path):
        raise argparse.ArgumentTypeError(
            'Use deno, node or quickjs, optionally followed by :/path/to/executable')
    return name, str(Path(path).expanduser()) if separator else None


def add_connection_arguments(parser):
    cookies = parser.add_mutually_exclusive_group()
    cookies.add_argument(
        '--cookies-from-browser', metavar='BROWSER', choices=sorted(SUPPORTED_BROWSERS),
        help='Read cookies from this browser, e.g. chrome or firefox')
    cookies.add_argument(
        '--cookies', metavar='FILE', help='Read an existing Netscape-format cookies file')
    parser.add_argument(
        '--browser-profile', metavar='PROFILE',
        help='Browser profile directory name (e.g. Default, "Profile 1") or full path; '
             'requires --cookies-from-browser')
    parser.add_argument(
        '--js-runtimes', metavar='RUNTIME[:PATH]', type=runtime_spec, action='append',
        help='Enable a JS runtime (repeatable); defaults to installed Deno and Node')


def connection_options(cookies_from_browser=None, browser_profile=None,
                       cookies=None, js_runtimes=None):
    if cookies and cookies_from_browser:
        raise ValueError('Choose --cookies or --cookies-from-browser, not both')
    if browser_profile and not cookies_from_browser:
        raise ValueError('--browser-profile requires --cookies-from-browser BROWSER')

    options = {}
    if cookies_from_browser:
        if cookies_from_browser not in SUPPORTED_BROWSERS:
            raise ValueError(f'Unsupported browser: {cookies_from_browser}')
        if browser_profile:
            if browser_profile.upper() in {'PROFILE_PATH', 'PROFILE', '/PATH/TO/PROFILE'}:
                raise ValueError(
                    'PROFILE_PATH is a placeholder. Open chrome://version in the '
                    'Chrome profile signed in to YouTube and copy its Profile Path. '
                    'Pass that path, or its directory name such as "Default" or "Profile 1".')
            profile_path = Path(browser_profile).expanduser()
            if profile_path.is_absolute() and not profile_path.is_dir():
                raise ValueError(f'Browser profile directory does not exist: {profile_path}')
            browser_profile = str(profile_path)
        options['cookiesfrombrowser'] = (cookies_from_browser, browser_profile, None, None)
    elif cookies:
        cookie_path = Path(cookies).expanduser()
        if not cookie_path.is_file():
            raise ValueError(f'Cookies file does not exist: {cookie_path}')
        options['cookiefile'] = str(cookie_path)

    if js_runtimes is None:
        runtimes = {name: {} for name in ('deno', 'node') if shutil.which(name)}
    else:
        runtimes = {name: {'path': path} if path else {} for name, path in js_runtimes}
    if runtimes:
        options['js_runtimes'] = runtimes
    else:
        print('Warning: no JavaScript runtime found. Install Deno or Node (22+). '
              'See https://github.com/yt-dlp/yt-dlp/wiki/EJS', file=sys.stderr)
    return options


def parse_connection_options(parser):
    # Check the URL before reporting extra positional values such as "chrome"
    # left over when an option was accidentally joined to the quoted URL.
    args, unknown = parser.parse_known_args()
    if any(option in args.url for option in (
            '--cookies', '--browser-profile', '--js-runtimes', '--output', '--quality')):
        parser.error('A command-line option appears to be attached to the URL. '
                     'Add a space after the closing quote around the URL.')
    if unknown:
        parser.error('unrecognized arguments: ' + ' '.join(unknown))
    try:
        options = connection_options(
            args.cookies_from_browser, args.browser_profile, args.cookies, args.js_runtimes)
    except ValueError as error:
        parser.error(str(error))
    return args, options


def print_connection_hint(error):
    message = str(error).lower()
    if 'sign in to confirm' in message or 'cookies are no longer valid' in message:
        print(
            'Hint: cookies may be expired or from a different browser profile. '
            'Confirm that YouTube opens while signed in using the selected profile, '
            'then retry with --cookies-from-browser BROWSER and the correct '
            '--browser-profile. Reading cookies successfully does not prove they '
            'are valid; a JavaScript runtime alone does not fix expired cookies.\n'
            'See https://github.com/yt-dlp/yt-dlp/wiki/Extractors#exporting-youtube-cookies',
            file=sys.stderr)
    elif 'could not find' in message and 'cookies database' in message:
        print(
            'Hint: use the actual browser profile directory. In Chrome, '
            'chrome://version shows Profile Path. PROFILE_PATH is a placeholder.',
            file=sys.stderr)
