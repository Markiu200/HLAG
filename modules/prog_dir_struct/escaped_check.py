# Own imports
from lib.base_check import BaseCheck


class EscapedCheck(BaseCheck):
    def check(self, document_node):
        if document_node.path.name.startswith((".", "_")):
            document_node.add_attribute("escaped")
        if document_node.parent and document_node.parent.has_attribute("escaped"):
            document_node.add_attribute("escaped")
        return "escaped"
