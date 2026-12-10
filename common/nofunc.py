# Purpose: Removes the 'no functions' sentence that the Olmo 3 template adds; it contradicts the text tool protocol.
# Used for site page: P1, P2 (generation)
BAD = " You do not currently have access to any functions. <functions></functions>"
def strip_nofunc(s):
    """Olmo-3 template appends BAD when no tools are passed; it contradicts our text tool protocol."""
    s = s.replace(BAD, "")
    assert "do not currently have access" not in s, "template still says no tools"
    return s
