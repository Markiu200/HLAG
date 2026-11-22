import os
# Own imports
from lib.base_check import BaseCheck


class DirMetaCheck(BaseCheck):
    def check(self, dir_node):
        result = dict()
        if len(dir_node.children) > 0:
            raw_pmmodule_instance = self.module_manager.get_module_by_codename("raw").module_instance
            for child in dir_node.children:
                if os.path.isfile(child.path):
                    if child.path.name == "_meta.txt" or child.path.name == "_metafile.txt":
                        got_meta = raw_pmmodule_instance.get_metadata(child.path, is_file=True)
                        dir_node.add_metadata(got_meta)
        return result
