from pathlib import PurePath
from importlib import import_module
#
from lib.module_manager import ModuleManager
from lib.imodule import IModule


def register(module_manager: ModuleManager):
    return ProgDirStruct(module_manager)


class ProgDirStruct(IModule):
    def __init__(self, module_manager: ModuleManager | None = None):
        super().__init__()
        self.module_path = PurePath(__file__).parent
        self.info = {
            "codename": "prog_dir_struct",
            "priority": 10,
            "controller": "null"
        }
        self.module_manager = module_manager
        if self.module_manager:
            self.config = module_manager.config

    def pm_init(self):
        if self.module_manager:
            # Register checks
            escaped_check = import_module("prog_dir_struct.escaped_check")
            dir_meta_check = import_module("prog_dir_struct.dir_meta_check")
            directory_check = import_module("prog_dir_struct.directory_check")
            self.module_manager.register_check(self.info.get("codename"), escaped_check.EscapedCheck(), "pre")
            self.module_manager.register_check(self.info.get("codename"), directory_check.DirectoryCheck(), "pre")
            self.module_manager.register_check(self.info.get("codename"), escaped_check.EscapedCheck(), "mid")
            self.module_manager.register_check(self.info.get("codename"), dir_meta_check.DirMetaCheck(self.module_manager), "post")

    def get_metadata(self, value, is_file: bool) -> dict:
        return dict()

    def parse(self, value, metadata: dict, is_file: bool) -> dict:
        return dict()
