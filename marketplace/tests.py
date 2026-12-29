from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Listing


User = get_user_model()


class MarketplacePublicFlowTests(TestCase):
    def setUp(self):
        self.seller = User.objects.create_user(
            username="seller",
            password="Strong-test-password-123",
        )
        self.listing = Listing.objects.create(
            owner=self.seller,
            title="آگهی آزمایشی",
            listing_type=Listing.ACCOUNT,
            description="توضیحات آزمایشی",
            price=1_000_000,
            contact="@private_seller_contact",
            phone="09120000000",
            status=Listing.APPROVED,
        )

    def test_public_detail_does_not_expose_seller_contact(self):
        response = self.client.get(
            reverse("marketplace:listing_detail", args=[self.listing.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.listing.title)
        self.assertNotContains(response, "@private_seller_contact")
        self.assertNotContains(response, "09120000000")

    def test_pending_listing_is_not_public(self):
        self.listing.status = Listing.PENDING
        self.listing.save(update_fields=["status"])

        response = self.client.get(
            reverse("marketplace:listing_detail", args=[self.listing.pk])
        )

        self.assertEqual(response.status_code, 404)

    def test_visitor_can_add_approved_listing_to_session_cart(self):
        response = self.client.post(
            reverse("marketplace:add_to_cart", args=[self.listing.pk])
        )

        self.assertRedirects(response, reverse("marketplace:cart"))
        self.assertEqual(
            self.client.session.get("lucas_cart"),
            [str(self.listing.pk)],
        )

    def test_signed_in_owner_cannot_add_own_listing_to_cart(self):
        self.client.force_login(self.seller)

        response = self.client.post(
            reverse("marketplace:add_to_cart", args=[self.listing.pk])
        )

        self.assertRedirects(
            response,
            reverse("marketplace:listing_detail", args=[self.listing.pk]),
        )
        self.assertEqual(self.client.session.get("lucas_cart", []), [])

    def test_cart_calculates_buyer_fee(self):
        session = self.client.session
        session["lucas_cart"] = [str(self.listing.pk)]
        session.save()

        response = self.client.get(reverse("marketplace:cart"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["cart_subtotal"], 1_000_000)
        self.assertEqual(response.context["cart_fee"], 70_000)
        self.assertEqual(response.context["cart_total"], 1_070_000)

    def test_removed_listing_is_pruned_from_cart(self):
        session = self.client.session
        session["lucas_cart"] = [str(self.listing.pk)]
        session.save()

        self.listing.status = Listing.SOLD
        self.listing.save(update_fields=["status"])

        response = self.client.get(reverse("marketplace:cart"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["cart_items"], [])
        self.assertEqual(self.client.session.get("lucas_cart"), [])
