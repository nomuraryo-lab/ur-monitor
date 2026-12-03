import unittest, json
from monitor import eligible, parse, fetch

class PriceTests(unittest.TestCase):
    def test_boundaries(self):
        rooms = [{'total': 149999}, {'total': 150000}, {'total': 150001}]
        self.assertEqual(eligible(rooms), rooms[:2])
    def test_historical_examples(self):
        # Historical examples from prior investigation, not live availability.
        data=[dict(danchiNm="井土ヶ谷東",roomCount=1,room=[dict(roomNmMain="2",roomNmSub="1013",rent="100100",commonfee="4600")]),dict(danchiNm="サンラフレ百合ヶ丘",roomCount=1,room=[dict(roomNmMain="15",roomNmSub="302",rent="150100",commonfee="4400")])]
        rows=parse(data,{"井土ヶ谷東","サンラフレ百合ヶ丘"})
        self.assertEqual([r["total"] for r in rows],[104700,154500])
        self.assertEqual([r["name"] for r in eligible(rows)],["井土ヶ谷東"])
    def test_missing(self):
        with self.assertRaises(ValueError):
            parse([dict(danchiNm="別の団地",roomCount=0)],{"井土ヶ谷東"})
    def test_zero(self):
        self.assertEqual(parse([dict(danchiNm="井土ヶ谷東",roomCount=0)],{"井土ヶ谷東"}),[])

def live_check():
    positive=negative=0
    for area,target in [("105","井土ヶ谷東"),("137","サンラフレ百合ヶ丘")]:
        data=fetch(area)
        rows=parse(data,{target})
        print("LIVE named target",target,json.dumps(rows,ensure_ascii=False))
        # Only evaluate the named controls; unrelated paginated complexes are not controls.
        for d in data:
            name="".join(d["danchiNm"].split())
            if name != target or int(d["roomCount"])<=0: continue
            rows=parse([d],{name})
            for r in rows:
                match=bool(eligible([r]))
                print("LIVE",json.dumps(r,ensure_ascii=False),"accepted",match)
                if match: positive+=1
                else: negative+=1
    print("LIVE TEST COUNTS",positive,negative)
    if not positive or not negative:
        raise RuntimeError("Both positive and negative live controls not observed; test inconclusive")

if __name__ == "__main__":
    import sys
    if "--live" in sys.argv: live_check()
    else: unittest.main()
