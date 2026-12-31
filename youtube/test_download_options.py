"""Offline regression tests; never read browser cookies or contact YouTube."""

import argparse
import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from youtube import download_audio, download_video, download_options


class ConnectionOptionsTests(unittest.TestCase):
    def parse(self, *args):
        parser = argparse.ArgumentParser()
        parser.add_argument('url')
        download_options.add_connection_arguments(parser)
        with patch('sys.argv', ['downloader', *args]):
            return download_options.parse_connection_options(parser)

    def test_browser_and_profile_are_passed_to_ytdlp(self):
        _, options = self.parse('https://example.com/own-video',
                                '--cookies-from-browser', 'chrome',
                                '--browser-profile', 'Profile 1', '--js-runtimes', 'node')
        self.assertEqual(options['cookiesfrombrowser'], ('chrome', 'Profile 1', None, None))
        self.assertEqual(options['js_runtimes'], {'node': {}})

    def test_invalid_cli_combinations_fail_before_extraction(self):
        cases = [
            ('--cookies-from-browser',),
            ('--browser-profile', 'Default'),
            ('--cookies-from-browser', 'chrome', '--browser-profile', 'PROFILE_PATH'),
            ('--cookies-from-browser', 'chrome', '--cookies', 'cookies.txt'),
            ('--js-runtimes', 'node:'),
            ('--js-runtimes', 'unsupported'),
        ]
        for flags in cases:
            with self.subTest(flags=flags), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as error:
                    self.parse('https://example.com/own-video', *flags)
                self.assertEqual(error.exception.code, 2)

    def test_attached_option_has_specific_diagnostic(self):
        for remaining in [(), ('chrome',)]:
            output = io.StringIO()
            with self.subTest(remaining=remaining), contextlib.redirect_stderr(output):
                with self.assertRaises(SystemExit):
                    self.parse('https://example.com/own-video--cookies-from-browser', *remaining)
            self.assertIn('Add a space', output.getvalue())

    def test_unknown_arguments_are_still_rejected(self):
        for remaining in [('chrome',), ('--typo',)]:
            output = io.StringIO()
            with self.subTest(remaining=remaining), contextlib.redirect_stderr(output):
                with self.assertRaises(SystemExit):
                    self.parse('https://example.com/own-video', *remaining)
            self.assertIn('unrecognized arguments', output.getvalue())

    def test_double_hyphen_in_video_id_is_accepted(self):
        args, _ = self.parse('https://www.youtube.com/watch?v=abc--123456',
                             '--js-runtimes', 'node')
        self.assertIn('abc--123456', args.url)

    def test_cookie_file_and_absolute_profile_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            cookies = path / 'cookies.txt'
            cookies.write_text('# Netscape HTTP Cookie File\n')
            options = download_options.connection_options(cookies=str(cookies))
            self.assertEqual(options['cookiefile'], str(cookies))
            options = download_options.connection_options('chrome', directory)
            self.assertEqual(options['cookiesfrombrowser'][1], directory)
            with self.assertRaisesRegex(ValueError, 'directory does not exist'):
                download_options.connection_options('chrome', str(path / 'missing'))
            with self.assertRaisesRegex(ValueError, 'file does not exist'):
                download_options.connection_options(cookies=str(path / 'missing'))

    def test_runtime_detection_uses_installed_node(self):
        with patch.object(download_options.shutil, 'which',
                          side_effect=lambda name: '/usr/bin/node' if name == 'node' else None):
            options = download_options.connection_options()
        self.assertEqual(options['js_runtimes'], {'node': {}})

    def test_explicit_runtime_path_overrides_detection(self):
        _, options = self.parse('https://example.com/own-video', '--js-runtimes',
                                'node:/custom/bin/node', '--js-runtimes', 'deno')
        self.assertEqual(options['js_runtimes'],
                         {'node': {'path': '/custom/bin/node'}, 'deno': {}})

    def test_missing_runtime_warns(self):
        output = io.StringIO()
        with patch.object(download_options.shutil, 'which', return_value=None), \
                contextlib.redirect_stderr(output):
            download_options.connection_options()
        self.assertIn('no JavaScript runtime found', output.getvalue())

    def test_both_downloaders_pass_options_and_reuse_extracted_info(self):
        for module, function in [(download_audio, download_audio.download_audio),
                                 (download_video, download_video.download_video)]:
            with self.subTest(module=module.__name__), tempfile.TemporaryDirectory() as directory:
                with patch.object(module.yt_dlp, 'YoutubeDL') as factory, \
                        contextlib.redirect_stdout(io.StringIO()):
                    ydl = factory.return_value.__enter__.return_value
                    # Missing title/duration should not prevent a download.
                    info = {'id': 'own-video', '_type': 'video'}
                    ydl.extract_info.return_value = info
                    options = {'cookiesfrombrowser': ('chrome', 'Default', None, None),
                               'js_runtimes': {'node': {}}}
                    self.assertTrue(function('https://example.com/own-video', directory,
                                             connection_options=options))
                    self.assertEqual(factory.call_args.args[0]['cookiesfrombrowser'],
                                     options['cookiesfrombrowser'])
                    self.assertEqual(factory.call_args.args[0]['js_runtimes'], {'node': {}})
                    ydl.extract_info.assert_called_once_with(
                        'https://example.com/own-video', download=False)
                    ydl.process_ie_result.assert_called_once_with(info, download=True)
                    ydl.download.assert_not_called()

    def test_imported_downloaders_detect_runtime_and_expand_output_path(self):
        for module, function in [(download_audio, download_audio.download_audio),
                                 (download_video, download_video.download_video)]:
            with self.subTest(module=module.__name__), tempfile.TemporaryDirectory() as directory:
                expanded = str(Path(directory) / 'exports')
                with patch.object(module.os.path, 'expanduser', return_value=expanded) as expand, \
                        patch.object(module.yt_dlp, 'YoutubeDL') as factory, \
                        patch.object(download_options.shutil, 'which',
                                     side_effect=lambda name: '/usr/bin/node' if name == 'node' else None), \
                        contextlib.redirect_stdout(io.StringIO()):
                    ydl = factory.return_value.__enter__.return_value
                    ydl.extract_info.return_value = {'id': 'own-video'}
                    self.assertTrue(function('https://example.com/own-video', '~/exports'))
                    expand.assert_called_once_with('~/exports')
                    options = factory.call_args.args[0]
                    self.assertEqual(options['js_runtimes'], {'node': {}})
                    self.assertEqual(options['outtmpl'], str(Path(expanded) / '%(title)s.%(ext)s'))
                    self.assertTrue(Path(expanded).is_dir())

    def test_explicit_empty_options_skip_automatic_runtime_detection(self):
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(download_video, 'build_connection_options') as build, \
                patch.object(download_video.yt_dlp, 'YoutubeDL') as factory, \
                contextlib.redirect_stdout(io.StringIO()):
            factory.return_value.__enter__.return_value.extract_info.return_value = {'id': 'own-video'}
            self.assertTrue(download_video.download_video(
                'https://example.com/own-video', Path(directory), connection_options={}))
            build.assert_not_called()

    def test_auth_failure_returns_false_with_hint(self):
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(download_video.yt_dlp, 'YoutubeDL') as factory, \
                contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()) as output:
            factory.return_value.__enter__.return_value.extract_info.side_effect = (
                RuntimeError('Sign in to confirm you’re not a bot'))
            self.assertFalse(download_video.download_video('https://example.com/own-video', directory))
        self.assertIn('cookies may be expired', output.getvalue())


if __name__ == '__main__':
    unittest.main()
