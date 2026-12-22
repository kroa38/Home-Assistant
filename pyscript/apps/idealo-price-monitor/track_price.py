import re
import yaml
from curl_cffi import requests
from bs4 import BeautifulSoup

def test_requirements():
    """pyscript.test_requirements"""
    import bs4
    import requests
    import yaml

    log.error(f"bs4 version: {bs4.__version__}")
    log.error(f"requests version: {requests.__version__}")
    log.error(f"pyyaml version: {yaml.__version__}")


""" read the producs.yaml file and scrap the idealo webpage for each product and print the best price """

# idealo.fr is protected by Akamai bot-detection, which blocks plain `requests`
# traffic (even from residential IPs) based on TLS/HTTP2 fingerprinting.
# curl_cffi impersonates a real browser's fingerprint to get past it.
IMPERSONATE = "chrome124"


def _parse_amount(text):
    """Convert a price string such as "93,85 € livraison incl." into 93.85."""
    cleaned = text.replace("\xa0", " ").strip()
    match = re.search(r"[\d]+(?:[.,]\d+)?", cleaned)
    if not match:
        return None
    return float(match.group(0).replace(",", "."))


def parse_price(offer):
    """Extract the item-only price from a productOffers-listItemOfferPrice <a> tag.

    Prefers the `price=` query parameter in the href (locale-independent),
    falling back to the visible text (e.g. "89,90 €") if needed.
    """
    href = offer.get("href", "")
    match = re.search(r"[?&]price=([\d.]+)", href)
    if match:
        return float(match.group(1))

    amount = _parse_amount(offer.get_text())
    if amount is None:
        raise ValueError(f"Could not parse price from offer: {offer.get_text()!r}")
    return amount


def extract_best_total_price(soup):
    """Return idealo's own flagged "Meilleur prix total" (best total, delivery-inclusive) price.

    idealo marks its own best-total-price offer in a `div.best-total-price-box` container.
    The price is parsed from the `price=` query parameter of the offer link inside it,
    falling back to the shipping-details text/title (e.g. "355,99 € livraison incl.").
    Returns None if the box isn't present on the page.
    """
    box = soup.find("div", class_="best-total-price-box")
    if box is None:
        return None

    offer_link = box.find("a", href=True)
    if offer_link is not None:
        match = re.search(r"[?&]price=([\d.]+)", offer_link["href"])
        if match:
            return float(match.group(1))

    shipping = box.find(
        "div", class_="productOffers-listItemOfferShippingDetails", title=True
    )
    if shipping is not None:
        return _parse_amount(shipping.get("title") or shipping.get_text())

    return None


def extract_best_total_seller(soup):
    """Return the seller name for idealo's "Meilleur prix total" offer.

    The shop logo (`img.productOffers-listItemOfferShopV2LogoImage`) isn't inside the
    `best-total-price-box` itself, but in the same enclosing offer row. Starting from the
    best-total-price-box, this walks up the ancestor chain until it finds one containing a
    shop logo image, and returns that image's `alt` text with the leading product-category
    segment dropped (e.g. "Casques d'escalade - Hardloop.fr - Marchand de Annecy" becomes
    "Hardloop.fr - Marchand de Annecy"). Returns None if no box or logo is found.
    """
    box = soup.find("div", class_="best-total-price-box")
    if box is None:
        return None

    ancestor = box
    while ancestor is not None:
        logo = ancestor.find("img", class_="productOffers-listItemOfferShopV2LogoImage")
        if logo is not None:
            alt = logo.get("alt")
            if alt is None:
                return None
            parts = alt.split(" - ", 1)
            return parts[1] if len(parts) > 1 else alt
        ancestor = ancestor.parent

    return None


def scrap_idealo_webpage():
    """pyscript.scrap_idealo_webpage"""

    # read the products.yaml file
    with open("products.yaml", "r") as f:
        data = yaml.safe_load(f)

    products = data["products"]

    # print(f"Loaded {products} products from products.yaml")

    # scrap the idealo webpage for each product and print the best price
    for product in products:
        url = product["url"]
        name = product["name"]
        target_price = product["target_price"]
        # print(f"Scraping {name} from {url}")

        response = requests.get(url, impersonate=IMPERSONATE, timeout=15)

        soup = BeautifulSoup(response.text, "html.parser")

        best_price = extract_best_total_price(soup)
        seller = extract_best_total_seller(soup)
        if best_price is None:
            offers = soup.find_all("a", class_="productOffers-listItemOfferPrice")
            if not offers:
                print(f"No offers found for {name}")
                continue
            best_price = min(parse_price(offer) for offer in offers)

        seller_suffix = f" (seller: {seller})" if seller else ""

        if target_price is not None and best_price <= target_price:
            print(f"{name}: {best_price:.2f} €{seller_suffix} (target price: {target_price:.2f} €) - BUY NOW!")
        else:
            print(f"{name}: {best_price:.2f} €{seller_suffix}")


if __name__ == "__main__":

    scrap_idealo_webpage()
