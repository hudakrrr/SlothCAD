"""Every colour of SlothCAD's interface, as named values the user can change.

``PALETTE`` lists them once: key, group, label (English, translated in the settings) and the
default for the light and the dark theme. ``COLORS[theme][key]`` is the value in use: the default,
or what the user picked in Settings > Appearance. Code never writes a colour down itself; it asks
for ``color('accent')`` (current theme) or ``COLORS[theme]['accent']``.

This module does not need Qt, so the document model can use it as well.
"""
import re

THEMES=('light','dark')
PALETTE=(
    # key             group                 label                               light      dark
    ('bg',            'Interface',          'Window background',                '#f3f3f2', '#1f1f1f'),
    ('panel',         'Interface',          'Panels, buttons and fields',       '#ffffff', '#2a2a2a'),
    ('bar',           'Interface',          'Menu bar, tab row and timeline',   '#e6e5e4', '#181818'),
    ('text',          'Interface',          'Text',                             '#2b2b2b', '#ececec'),
    ('muted',         'Interface',          'Secondary text',                   '#6b6b6b', '#a6a6a6'),
    ('border',        'Interface',          'Borders and dividers',             '#d0cfce', '#454545'),
    ('accent',        'Interface',          'Accent',                           '#bf5600', '#ff8c2b'),
    ('active',        'Interface',          'Accent under the pointer',         '#9c4600', '#ffa95c'),
    ('ontick',        'Interface',          'Text and ticks on the accent',     '#ffffff', '#1a1a1a'),
    ('hover',         'Interface',          'Button under the pointer',         '#fbeadb', '#3b3128'),
    ('selected',      'Interface',          'Selected button or row',           '#f8cfa8', '#5e3c1d'),
    ('icon',          'Interface',          'Tool icons',                       '#3a3a3a', '#ececec'),
    ('ok',            'Interface',          'Done / fully constrained',         '#2f8f5b', '#5fc98a'),
    ('error',         'Interface',          'Errors and warnings',              '#c62828', '#ff5252'),

    ('body',          '3D view',            'Bodies',                           '#ee8130', '#ee8130'),
    ('canvas',        '3D view',            'Background',                       '#efeeed', '#1c1c1c'),
    ('grid',          '3D view',            'Grid lines',                       '#d6d5d4', '#303030'),
    ('major',         '3D view',            'Major grid lines',                 '#bdbcba', '#484848'),
    ('axis_x',        '3D view',            'X axis and YZ plane',              '#d0545c', '#e0606a'),
    ('axis_y',        '3D view',            'Y axis and XZ plane',              '#3fa468', '#4bb97a'),
    ('axis_z',        '3D view',            'Z axis and XY plane',              '#4b86d8', '#5a97ea'),
    ('cube',          '3D view',            'View cube',                        '#5c5c5c', '#dedede'),
    ('section',       '3D view',            'Section cut',                      '#8f8a85', '#c4bfb9'),
    ('construction',  '3D view',            'Construction planes and axes',     '#8a6a35', '#c9a66b'),
    ('measure',       '3D view',            'Measurements',                     '#2b2b2b', '#f2f2f2'),

    ('selection',     'Selection and handles','Selected geometry',              '#3b2a1c', '#ffe0b8'),
    ('selection_core','Selection and handles','Selected outline, inner line',   '#ffb066', '#ffffff'),
    ('selection_fill','Selection and handles','Selected profile',               '#ff9a3c', '#ffc98a'),
    ('hoverline',     'Selection and handles','Outline under the pointer',      '#7a3c00', '#ffd08a'),
    ('highlight',     'Selection and handles','Face under the pointer',         '#fff0d8', '#fff0d8'),
    ('box_inside',    'Selection and handles','Selection box (inside)',         '#c25a00', '#ff9a3c'),
    ('box_touch',     'Selection and handles','Selection box (touching)',       '#3a9a5f', '#58c27d'),
    ('handle',        'Selection and handles','Drag arrows',                    '#d96a00', '#ffc46b'),
    ('preview',       'Selection and handles','Preview outlines',               '#a85a00', '#ffc069'),
    ('badge',         'Selection and handles','Value label background',         '#1c1c1c', '#141414'),
    ('badge_text',    'Selection and handles','Value label text',               '#f5f5f5', '#f5f5f5'),

    ('drawing',       'Sketches',           'Lines being edited',               '#bf5600', '#ffa24d'),
    ('activefill',    'Sketches',           'Closed area being edited',         '#f6e0cb', '#3d2c1d'),
    ('sketch',        'Sketches',           'Finished sketches',                '#5f5f5f', '#c9c7c4'),
    ('fill',          'Sketches',           'Finished sketch area',             '#dcdad8', '#484644'),
    ('constraint',    'Sketches',           'Dimension lines',                  '#7b6a58', '#cdb497'),
    ('reference',     'Sketches',           'References and pattern axis',      '#b0468a', '#e07ab8'),
)
KEYS=tuple(entry[0] for entry in PALETTE)
DEFAULTS={theme:{entry[0]:entry[3+index] for entry in PALETTE} for index,theme in enumerate(THEMES)}
SHADES={'light':'rgba(0,0,0,22)','dark':'rgba(0,0,0,95)'}      # soft darkening behind tabs and cards
# Changed in place, so ``from ui_colors import COLORS`` always sees the current values.
COLORS={theme:dict(DEFAULTS[theme],shade=SHADES[theme]) for theme in THEMES}
_active='dark'


def activate(theme):
    global _active
    if theme not in COLORS:raise ValueError('Unknown theme')
    _active=theme


def color(key):
    """The current value (``#rrggbb``) of a named colour in the active theme."""
    return COLORS[_active][key]


def valid(value):return isinstance(value,str) and re.fullmatch('#[0-9a-fA-F]{6}',value) is not None


def set_color(theme,key,value=None):
    """Change one colour; ``None`` puts the default back."""
    if key not in DEFAULTS[theme]:raise ValueError('Unknown colour')
    if value is not None and not valid(value):raise ValueError('Invalid colour')
    COLORS[theme][key]=value.lower() if value else DEFAULTS[theme][key]


def overrides():
    """Only what differs from the defaults: ``{theme: {key: value}}``."""
    return {theme:{key:COLORS[theme][key] for key in KEYS if COLORS[theme][key]!=DEFAULTS[theme][key]} for theme in THEMES}


def set_overrides(values):
    """Replace all changes; unknown names and broken values are ignored."""
    for theme in THEMES:
        changed=values.get(theme,{}) if isinstance(values,dict) else {}
        if not isinstance(changed,dict):changed={}
        for key in KEYS:
            value=changed.get(key);set_color(theme,key,value if valid(value) else None)
