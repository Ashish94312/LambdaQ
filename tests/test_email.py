from extractor.email_field import extract_email

def test_extract_email():
    text = "Please contact us at john.doe@example.com for more information."
    email = extract_email(text)
    assert email == "john.doe@example.com"


def test_extract_email_not_found():
    text = "Please contact us for more information."
    email = extract_email(text)
    assert email is None


def test_extract_email_multiple():
    text = "Please contact us at john.doe@example.com or jane.smith@example.com for more information."
    email = extract_email(text)
    assert email == "john.doe@example.com"
    