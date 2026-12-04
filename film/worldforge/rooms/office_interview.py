"""Office, interview variant: one wooden desk at (0, -3.6), boss chair behind it, visitor chair in front, growth chart."""
from . import office


def build(tex_dir):
    return office.build(tex_dir, interview=True)
