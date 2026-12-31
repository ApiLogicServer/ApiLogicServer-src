"""Which parts of the voice recording are used. fit.py and callouts.py both read this, so every other time stays in seconds of the ORIGINAL recording."""
OPEN=6.1                            # the new opening (opening_1.m4a, to 36.3) replaces the first recording up to 30.2: file second = original second + 6.1
START,END=1.1-OPEN,227.5
def intro(t): return t-OPEN         # second of the new opening -> the seconds used everywhere else
CUTS=[(165.7,169.6),                # "Then it asks what only the business knows": cut, Val found it unclear
      (203.6,205.1)]                # "AI generated", said twice
PAUSES=[(126.2,3.0)]                # (where, how long) added silence: after "So, you can trust the rules", the high point
QUIET=232.8                         # the added silence is the recording's own quiet, put at the end of the joined file (3 seconds of it)
def film(t):                        # second of the recording -> second of the film. (t, s) means s seconds of film after t
    if isinstance(t,tuple): return film(t[0])+t[1]
    return t-START-sum(min(t,b)-a for a,b in CUTS if t>a)+sum(s for a,s in PAUSES if t>a)
