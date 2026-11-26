# Own imports
from lib.base_check import BaseCheck


class NavSeparatorCheck(BaseCheck):
    def check(self, document_node):
        if document_node.metadata.get("nav-separator"):
            document_node.add_attribute("escaped")
        return "nav-separator"
