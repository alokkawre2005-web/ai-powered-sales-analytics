"""Optional OpenAI explanation of aggregate, locally computed evidence."""
import json
import os
import urllib.error
import urllib.request
import urllib.parse


def check_connection():
    """Check key and model access without generating a response."""
    key = os.environ.get('OPENAI_API_KEY')
    if not key:
        raise ValueError('No API key is visible to this app. Set it in the terminal and restart.')
    model = os.environ.get('OPENAI_MODEL', 'gpt-4.1-mini')
    url = 'https://api.openai.com/v1/models/' + urllib.parse.quote(model, safe='')
    request = urllib.request.Request(url, headers={'Authorization': f'Bearer {key}'})
    try:
        with urllib.request.urlopen(request, timeout=15):
            return 'Key and model are recognized. Generation may still require available API quota.'
    except urllib.error.HTTPError as exc:
        status = exc.code
        exc.close()
        messages = {401: 'API key rejected. Set a valid key and restart the app.',
                    403: 'Project permissions do not allow access to this model.',
                    404: 'Model unavailable. Check OPENAI_MODEL and project access.',
                    429: 'API rate or quota limit reached. Check API usage and billing.'}
        raise ValueError(messages.get(status, f'API check failed (HTTP {status}).')) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ValueError('Could not reach OpenAI. Check your internet connection or proxy.') from None


def explain_insights(insights):
    key = os.environ.get('OPENAI_API_KEY')
    if not key:
        raise ValueError('Set OPENAI_API_KEY in the app environment to enable AI explanations.')
    body = json.dumps({
        'model': os.environ.get('OPENAI_MODEL', 'gpt-4.1-mini'),
        'store': False,
        'instructions': ('Explain the supplied sales observations in plain language. '
                         'Use only the provided figures. Separate observations from recommendations. '
                         'Do not claim causation. Keep the answer concise.'),
        'input': json.dumps(insights, ensure_ascii=False),
        'max_output_tokens': 600,
    }).encode('utf-8')
    request = urllib.request.Request('https://api.openai.com/v1/responses', data=body,
        headers={'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            data = json.load(response)
    except urllib.error.HTTPError as exc:
        try:
            error = json.load(exc).get('error', {})
            code = error.get('code', '') if isinstance(error, dict) else ''
        except (ValueError, OSError):
            code = ''
        finally:
            exc.close()
        messages = {
            401: 'API key rejected. Check that the key is valid and restart the app after setting it.',
            403: 'API access denied. Check project permissions and model access.',
            404: 'Model or endpoint unavailable. Check OPENAI_MODEL and your project access.',
            429: 'API rate or quota limit reached. Check API usage and billing, or try again later.',
        }
        if code == 'insufficient_quota':
            message = 'API quota exhausted. Check your API project billing and usage limits.'
        else:
            message = messages.get(exc.code, f'API request failed (HTTP {exc.code}). Try again later or check API settings.')
        raise ValueError(message) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ValueError('Could not connect to the AI service. Check your internet connection or proxy and try again.') from None
    parts = [item.get('text', '') for output in data.get('output', [])
             if output.get('type') == 'message' for item in output.get('content', [])
             if item.get('type') == 'output_text']
    if not parts:
        raise ValueError('The AI service returned no explanation.')
    return '\n'.join(parts)
