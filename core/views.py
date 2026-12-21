from django.shortcuts import render, redirect


def home(request):
    return render(request, 'home.html')


def explore(request):
    return redirect('marketplace:home')


def about(request):
    return render(request, 'about.html')


# =============== LUCAS SHOP SEO ===============

from django.http import HttpResponse
from django.utils import timezone
from django.db.models import Q
from xml.etree.ElementTree import Element, SubElement, tostring


def robots_view(request):
    content = """User-agent: *
Allow: /

Disallow: /admin/
Disallow: /shop/cart/
Disallow: /shop/listing/new/
Disallow: /shop/my-listings/
Disallow: /shop/manage-listings/

Sitemap: https://www.clashlucas.shop/sitemap.xml
"""
    return HttpResponse(
        content,
        content_type="text/plain; charset=utf-8"
    )


def sitemap_view(request):
    from marketplace.models import Listing

    domain = "https://www.clashlucas.shop"

    root = Element(
        "urlset",
        xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
    )

    def add_url(location, lastmod=None):
        item = SubElement(root, "url")
        SubElement(item, "loc").text = domain + location

        if lastmod:
            SubElement(item, "lastmod").text = lastmod.date().isoformat()

    add_url("/")
    add_url("/about/")
    add_url("/shop/")

    now = timezone.now()

    listings = Listing.objects.filter(
        status=Listing.APPROVED
    ).filter(
        Q(expires_at__isnull=True) |
        Q(expires_at__gt=now)
    ).only("id", "created_at")

    for listing in listings:
        add_url(
            f"/shop/listing/{listing.pk}/",
            listing.created_at
        )

    xml = tostring(
        root,
        encoding="utf-8",
        xml_declaration=True
    )

    return HttpResponse(
        xml,
        content_type="application/xml; charset=utf-8"
    )
