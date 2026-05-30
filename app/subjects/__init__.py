"""Subject plugins.

Each subpackage here (e.g. ``math``) exposes a module-level ``SUBJECT`` of type
``app.subjects.registry.Subject``. The registry auto-discovers them, so adding a
new subject (physics, chemistry, CS, econ, finance, ...) is just dropping a new
folder here with an ``__init__.py`` that defines ``SUBJECT`` — no core changes.
"""
