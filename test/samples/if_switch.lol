BTW Test: comparison, boolean ops, if-then, switch-case
HAI
WAZZUP
I HAS A num ITZ 7
I HAS A day ITZ 2
I HAS A flag ITZ WIN
BUHBYE
BOTH SAEM num AN 7
O RLY?
YA RLY
VISIBLE "num is 7"
NO WAI
VISIBLE "num is not 7"
OIC
DIFFRINT num AN SMALLR OF num AN 5
O RLY?
YA RLY
VISIBLE "num is greater than 5"
NO WAI
VISIBLE "num is 5 or less"
OIC
BOTH OF flag AN BOTH SAEM num AN 7
O RLY?
YA RLY
VISIBLE "both true"
OIC
NOT flag
O RLY?
YA RLY
VISIBLE "flag is false"
NO WAI
VISIBLE "flag is true"
OIC
ALL OF flag AN NOT FAIL AN EITHER OF FAIL AN WIN MKAY
O RLY?
YA RLY
VISIBLE "all true"
NO WAI
VISIBLE "not all true"
OIC
SUM OF day AN 0
WTF?
OMG 1
VISIBLE "one"
GTFO
OMG 2
VISIBLE "two"
OMG 3
VISIBLE "three (fall-through)"
GTFO
OMGWTF
VISIBLE "other"
OIC
BOTH SAEM num AN 99
WTF?
OMG WIN
VISIBLE "matched 99"
GTFO
OMGWTF
VISIBLE "default case"
OIC
KTHXBYE
BTW ---- EXPECTED OUTPUT ----
BTW num is 7
BTW num is greater than 5
BTW both true
BTW flag is true
BTW all true
BTW two
BTW three (fall-through)
BTW default case
