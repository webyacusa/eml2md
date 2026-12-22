import base64
import email
import unittest

from eml2md import extract_email_parts


class BodyDecodingTests(unittest.TestCase):
    def extract_body(self, subtype, charset, payload):
        message = email.message_from_bytes(
            f'Content-Type: text/{subtype}; charset="{charset}"\r\n'.encode()
            + b'Content-Transfer-Encoding: base64\r\n\r\n'
            + base64.b64encode(payload)
        )
        return extract_email_parts(message)['body']

    def test_unknown_charset_falls_back_to_utf8(self):
        text = '移行テスト'
        for subtype, body in [('plain', text), ('html', f'<p>{text}</p>')]:
            with self.subTest(subtype=subtype):
                self.assertEqual(self.extract_body(subtype, 'x-unknown', body.encode()), text)

    def test_declared_encoding_is_used_when_known(self):
        self.assertEqual(self.extract_body('plain', 'iso-8859-1', b'Caf\xe9'), 'Café')

    def test_invalid_utf8_keeps_existing_fallback(self):
        self.assertEqual(self.extract_body('plain', 'utf-8', b'a\xffb'), 'ab')
