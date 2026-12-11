import os

from core.library import Library
from core.settings import SettingsManager
from core.playlist import PlaylistManager
from core.auth import Auth
from core.paths import DATA_DIR


def test_default_data_paths_are_absolute_and_in_one_folder():
    for obj in (Library, SettingsManager, PlaylistManager, Auth):
        path = obj.__init__.__defaults__[0]
        assert os.path.isabs(path)
        assert os.path.dirname(path) == str(DATA_DIR)


def test_changing_working_directory_does_not_move_data(tmp_path, monkeypatch):
    before = Library.__init__.__defaults__[0]
    monkeypatch.chdir(tmp_path)
    # Defaults are fixed when the module loads, so a chdir (which Windows
    # file dialogs do) can't send saves to a different "data" folder.
    assert Library.__init__.__defaults__[0] == before
