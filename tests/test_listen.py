import unittest
from vox import listen,pulse


class Collection(unittest.TestCase):
    def test_brief(self):
        link=["Evidence","https://example.org"]
        brief=dict(words="paired",date="Today",audit="One thread",
                   sections=[dict(heading="Scope",text="Example",links=[link])])
        pulse.validate_brief(brief)
        link[1]="javascript:void(0)"
        for value in (brief,None,{**brief,"sections":[[]]}):
            with self.assertRaises(ValueError):
                pulse.validate_brief(value)

    def setUp(self):
        self.req=dict(site="travel",question="123",start="2025-01-01",end="2025-02-01",reviewed=True)

    def test_limits_before_network(self):
        for changes in [dict(site="unknown"),dict(reviewed=False),dict(question="1/2"),
                        dict(end="2026-01-01"),dict(end="2025-01-01")]:
            with self.assertRaises(ValueError):
                listen.collect({**self.req,**changes},lambda _:self.fail("Unexpected network call"))

    def test_fixed_route_and_license(self):
        allowed=dict(content_license="CC BY-SA 4.0",post_id=123,comment_id=1,creation_date=1735689600,
                     body="<i>train</i> @example",score=2,owner={"display_name":"Fixture"})
        calls=[]
        def fetch(url):
            calls.append(url)
            return dict(items=[allowed,dict(allowed,content_license="unknown")],has_more=True)
        spec=listen.collect(self.req,fetch)
        self.assertEqual(len(calls),1)
        self.assertTrue(calls[0].startswith("https://api.stackexchange.com/2.3/posts/123/comments?"))
        self.assertEqual(len(spec["items"]),1)
        row=spec["items"][0]
        pulse.normalize_piece(row,spec)
        self.assertNotIn("@",row["body"])
        self.assertEqual(row["meta"]["credit"],"Fixture")

    def test_registry(self):
        self.assertTrue(all(r["draw"] and r["checkResult"] and r["cost"] for r in pulse.REGISTRY))
        self.assertTrue(set(listen.SITES)<=pulse.PERMITTED)
        self.assertEqual(len({r["id"] for r in pulse.REGISTRY}),len(pulse.REGISTRY))
