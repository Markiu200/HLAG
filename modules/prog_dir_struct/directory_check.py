# Own imports
from lib.base_check import BaseCheck


class DirectoryCheck(BaseCheck):
    def check(self, document_node):
        document_node.add_attribute("directory")
        return "directory"
