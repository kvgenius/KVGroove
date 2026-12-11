import tkinter as tk
from core.library import Library, Track
from core.playlist import PlaylistManager
from core.queue import PlayQueue
from ui.library_view import LibraryView
from ui.playlist_view import PlaylistView
from ui.queue_view import QueueView


def make_track(path, title='T'):
    return Track(path=path, title=title, artist='A', album='AL', duration=12)


def test_library_view_refresh_and_search(tk_root, tmp_path):
    lib_file = tmp_path / 'lib.json'
    lib = Library(str(lib_file))
    t1 = make_track(str(tmp_path / 'a.mp3'), 'Hello')
    t2 = make_track(str(tmp_path / 'b.mp3'), 'World')
    lib.tracks = [t1, t2]

    settings = type('S', (), {
        'is_favorite': lambda self, p: False,
        'get_favorites': lambda self: [],
        'get_recently_played': lambda self: []
    })()

    lv = LibraryView(tk_root, lib, lambda t: None, lambda t: None, lambda t,n: None, lambda: [], settings)
    lv._on_search()
    assert 'tracks' in lv.status_var.get() or '0' in lv.status_var.get()
    lv._sort_by('title')


def test_playlist_view_basic_ops(tk_root, tmp_path):
    pm_file = tmp_path / 'pl.json'
    pm = PlaylistManager(str(pm_file))
    lib = Library(str(tmp_path / 'lib2.json'))
    t = make_track(str(tmp_path / 'song.mp3'), 'S')
    lib.tracks = [t]

    pv = PlaylistView(tk_root, pm, lib, lambda tr: None, lambda lst: None)
    pl = pm.create_playlist('P')
    pm.add_track_to_playlist(pl.name, t.path)
    pv._refresh_playlist_list()
    pv._on_playlist_select()


def test_queue_view_refresh_and_now_playing(tk_root, tmp_path):
    lib = Library(str(tmp_path / 'lib3.json'))
    t = make_track(str(tmp_path / 's.mp3'), 'Song')
    lib.tracks = [t]
    q = PlayQueue()
    q.add(t.path)
    q.play_index(0)

    qv = QueueView(tk_root, q, lib, lambda idx: None)
    qv.refresh()
    assert 'tracks' in qv.status_var.get() or '0' in qv.status_var.get()
    qv.set_now_playing(t)
    assert 'Song' in qv.now_playing_var.get()


def _library_view(tk_root, tmp_path, titles, favorites=(), recent=()):
    lib = Library(str(tmp_path / 'lib_sort.json'))
    lib.tracks = [make_track(str(tmp_path / f'{i}.mp3'), t)
                  for i, t in enumerate(titles)]
    fav = {str(tmp_path / f'{titles.index(t)}.mp3') for t in favorites}
    rec = [str(tmp_path / f'{titles.index(t)}.mp3') for t in recent]
    settings = type('S', (), {
        'is_favorite': lambda self, p: p in fav,
        'get_favorites': lambda self: list(fav),
        'get_recently_played': lambda self: rec,
    })()
    lv = LibraryView(tk_root, lib, lambda t: None, lambda t: None,
                     lambda t, n: None, lambda: [], settings)
    return lv, lib


def _titles(lv):
    return [t.title for t in lv.displayed_tracks]


def test_library_view_defaults_to_title_a_to_z(tk_root, tmp_path):
    lv, _ = _library_view(tk_root, tmp_path, ['banana', 'Cherry', 'apple'])
    assert _titles(lv) == ['apple', 'banana', 'Cherry']


def test_library_view_refresh_keeps_sort_and_view(tk_root, tmp_path):
    lv, lib = _library_view(tk_root, tmp_path, ['b', 'a', 'c', 'd'], favorites=['b', 'c', 'd'])
    lv._sort_by('title')  # flips to Z-A
    assert _titles(lv) == ['d', 'c', 'b', 'a']

    lv.view_var.set('favorites')
    lv._on_view_change()
    assert _titles(lv) == ['d', 'c', 'b']

    # Deleting a track then refreshing must not reset view or order
    lib.delete_track_file(lib.tracks[0].path)  # removes 'b'
    lv.refresh()
    assert lv.current_view == 'favorites'
    assert _titles(lv) == ['d', 'c']


def test_library_view_refresh_keeps_search(tk_root, tmp_path):
    lv, lib = _library_view(tk_root, tmp_path, ['alpha', 'alps', 'beta'])
    lv.search_var.set('alp')
    assert _titles(lv) == ['alpha', 'alps']
    lib.delete_track_file(lib.tracks[0].path)  # removes 'alpha'
    lv.refresh()
    assert _titles(lv) == ['alps']


def test_library_view_recent_keeps_play_order_until_sorted(tk_root, tmp_path):
    lv, _ = _library_view(tk_root, tmp_path, ['a', 'b', 'c'], recent=['c', 'a', 'b'])
    lv.view_var.set('recent')
    lv._on_view_change()
    assert _titles(lv) == ['c', 'a', 'b']
    lv._sort_by('title')
    assert _titles(lv) == ['a', 'b', 'c']


def test_library_view_toggle_favorite_keeps_order(tk_root, tmp_path):
    lv, lib = _library_view(tk_root, tmp_path, ['d', 'b', 'a', 'c'])
    favs = set()
    lv.settings.toggle_favorite = lambda p: favs.symmetric_difference_update({p})
    lv.settings.is_favorite = lambda p: p in favs
    lv._sort_by('title')  # Z-A
    assert _titles(lv) == ['d', 'c', 'b', 'a']
    lv.tree.selection_set(lv.tree.get_children()[1])  # 'c'
    lv._toggle_favorite()
    assert _titles(lv) == ['d', 'c', 'b', 'a']
    assert lv.view_var.get() == 'all'
