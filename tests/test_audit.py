import unittest

from rootly_sdk.models.audit import Audit
from rootly_sdk.models.audit_item_type import check_audit_item_type


class TestAuditItemType(unittest.TestCase):
    def test_accepts_an_item_type_added_to_the_api_after_the_sdk_was_generated(self) -> None:
        self.assertEqual(check_audit_item_type("AlertGroupCondition"), "AlertGroupCondition")

    def test_keeps_known_item_types_and_none(self) -> None:
        self.assertEqual(check_audit_item_type("AlertRoute"), "AlertRoute")
        self.assertIsNone(check_audit_item_type(None))

    def test_parses_an_audit_whose_item_type_the_sdk_does_not_know(self) -> None:
        audit = Audit.from_dict(
            {
                "event": "reorder",
                "created_at": "2026-12-04T12:00:00Z",
                "item_type": "AlertGroup",
                "object_changes": {"position": [2, 1]},
            }
        )

        self.assertEqual(audit.item_type, "AlertGroup")
        self.assertEqual(audit.event, "reorder")
        self.assertEqual(audit.to_dict()["item_type"], "AlertGroup")


if __name__ == "__main__":
    unittest.main()
