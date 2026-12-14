# tools/inventory.py
def register( sub ):
    p = sub.add_parser("inventory",
                       help = "Lets you know what you're missing.",
                       description = "" )
    p.set_defaults( run=run )

def run( args ):
    return 0
