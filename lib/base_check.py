from abc import ABC, abstractmethod
# Own imports
if __name__ == '__main__':
    from sys import path as sys_path
    from pathlib import PurePath
    sys_path.append(str(PurePath(__file__).parent.parent))
from lib.document_node import DocumentNode
from lib.module_manager import ModuleManager


class BaseCheck(ABC):
    def __init__(self, module_manager: ModuleManager | None = None):
        self.check_priority = 10
        self.module_manager = module_manager

    @abstractmethod
    def check(self, node: DocumentNode):
        pass
