"""The sign-in page, the same in every layout."""

FORM = """<h1>Sign in</h1>{problem}
<form action="/sign-in" method="post">
  <label>User name <input name="username" data-testid="username" autocomplete="username"></label>
  <label>Password <input type="password" name="password" data-testid="password"></label>
  <button>Sign in</button>
</form>"""


def sign_in(problem=""):
    return FORM.format(problem=f'<p role="alert">{problem}</p>' if problem else "")


def welcome(username):
    return f'<h1>Welcome</h1><p data-testid="greeting">Signed in as {username}</p>'
