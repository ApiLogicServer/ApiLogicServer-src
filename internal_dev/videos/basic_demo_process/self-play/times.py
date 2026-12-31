"""Which parts of the voice recording are used. fit.py and callouts.py both read this, so every other time stays in seconds of the ORIGINAL recording."""
START,END=0.7,227.5
CUTS=[(165.7,169.6)]                # "Then it asks what only the business knows": cut, Val found it unclear
def film(t): return t-START-sum(min(t,b)-a for a,b in CUTS if t>a)     # second of the recording -> second of the film
