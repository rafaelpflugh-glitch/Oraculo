# memory/knowledge_graph.py


class KnowledgeGraph:

    def __init__(self):

        self.nodes = {}

    # =====================================
    # LINK
    # =====================================
    def connect(

        self,

        source,

        relation,

        target

    ):

        self.nodes.setdefault(

            source,

            []

        ).append(

            {

                "relation": relation,

                "target": target

            }

        )

    # =====================================
    # QUERY
    # =====================================
    def query(self, node):

        return self.nodes.get(node, [])

    # =====================================
    # REPORT
    # =====================================
    def report(self):

        return self.nodes


knowledge_graph = KnowledgeGraph()