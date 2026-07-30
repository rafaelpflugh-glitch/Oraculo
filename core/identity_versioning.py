# core/identity_versioning.py


class IdentityVersioning:

    def __init__(self):

        self.current_version = 1

        self.timeline = []

    # =====================================
    # CREATE VERSION
    # =====================================
    def create(

        self,

        description

    ):

        self.current_version += 1

        version = {

            "version":

                self.current_version,

            "description":

                description

        }

        self.timeline.append(

            version

        )

        return version

    # =====================================
    # REPORT
    # =====================================
    def report(self):

        return {

            "current":

                self.current_version,

            "timeline":

                self.timeline

        }


identity_versioning = (

    IdentityVersioning()

)