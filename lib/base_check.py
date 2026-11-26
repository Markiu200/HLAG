from abc import ABC, abstractmethod
# Own imports
if __name__ == '__main__':
    from sys import path as sys_path
    from pathlib import PurePath
    sys_path.append(str(PurePath(__file__).parent.parent))
from lib.document_node import DocumentNode


class BaseCheck(ABC):
    def __init__(self, module_manager=None, check_priority=10):
        self.check_priority = check_priority
        self.module_manager = module_manager

    @abstractmethod
    def check(self, node: DocumentNode):
        pass
