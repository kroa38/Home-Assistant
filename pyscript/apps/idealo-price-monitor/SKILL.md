---
name: homeassistant-pyscript-idealo-price-tracker
description: "Track a price and store it to a sqlite db"
---

## Description

This skill describe how to track a price from the __idealo.fr__ web site
It uses the __pyscript__ custom-component to scrap the price from the web page and store it in a sensor attribute.
The product is specified inside the file product.yaml with is name, url and target price. 
The best price is stored in a sqlite database for further analysis.

Each offer on the idealo product page is listed in a block such as:

```html
<a class="productOffers-listItemOfferPrice" href="/relocator/relocate?categoryId=9272&offerKey=fb8d6f67ed1c0670551f6286d02c79ae&pos=1&price=355.99&productid=205479003&sid=330962&type=offer" target="_blank" rel="noopener nofollow">
                355,99&nbsp;€</a>
```

idealo itself flags its preferred "Meilleur prix total" (best total price, delivery included) offer
in a `div.best-total-price-box` container, e.g.:

```html
<div class="best-total-price-box">
    <div class="best-total-price">
        <span><a href="/relocator/relocate?...&price=355.99&...">
            <span class="productOffers-listItemOfferBestTotalPrice">Meilleur prix total</span>
        </a></span>
    </div>
    <div class="line-offer-view productOffers-listItemOfferShippingDetails show-for-large withBestTotalPrice">
        <a href="/relocator/relocate?...&price=355.99&...">
            <div class="productOffers-listItemOfferShippingDetails" title="355,99&nbsp;€ livraison incl.">
                355,99&nbsp;€ livraison incl.</div>
        </a>
    </div>
</div>
```

The script first looks for this `div.best-total-price-box` and parses the price from the `price=`
query parameter of its offer link (falling back to the shipping-details text/title, e.g.
"355,99 € livraison incl."). This is idealo's own delivery-inclusive "best price" pick, so it can
differ from the cheapest item-only price (a cheaper item can have higher delivery fees, making its
total higher than another offer).

If the page doesn't have a `best-total-price-box` (e.g. a single-offer listing), the script falls
back to scraping every `a.productOffers-listItemOfferPrice` element and parsing the item-only price
from the `price=` query parameter of its `href` (or the visible text, e.g. "355,99 €", if that's
absent), taking the lowest one.

### Seller name

The seller for the best-total-price offer is read from the shop logo's `alt` attribute, e.g.:

```html
<img class="productOffers-listItemOfferShopV2LogoImage" src="//cdn.idealo.com/folder/Shop/309/4/309499/s4_shop_160x60.png" alt="Casques d'escalade - Hardloop.fr - Marchand de Annecy">
```

This `img` isn't inside the `best-total-price-box` itself, but in the same enclosing offer row.
`extract_best_total_seller()` starts at the `best-total-price-box` and walks up its ancestors until
it finds one containing a `img.productOffers-listItemOfferShopV2LogoImage` descendant, then returns
that image's `alt` text as the seller name.

### Anti-bot protection (important)

idealo.fr is protected by **Akamai Bot Manager**. Plain `requests` calls are blocked with an HTTP 403
("Sorry! Something has gone wrong..." block page with an Akamai-style reference ID), even from a
residential/home IP — this is TLS/HTTP2 fingerprint-based detection, not just IP reputation or
missing headers. The fix is to use **`curl_cffi`** instead of `requests`, which impersonates a real
browser's TLS/HTTP2 fingerprint:

```python
from curl_cffi import requests

response = requests.get(url, impersonate="chrome124", timeout=15)
```

This is a drop-in-ish replacement (same `.get()`/`.text`/`.status_code` API) and reliably gets past
the block without needing a full headless browser.

A script is used to scrap the price from the web page and store it in a sensor attribute.

## Prerequisites

- Home-assistant OS on Rpi5 and pyscript custom-component v3.0.1 installed
- python requirements:
  - bs4 (BeautifulSoup) library installed in your Home-assistant environment
  - curl_cffi (used instead of `requests`/`urllib` to bypass idealo.fr's Akamai bot-detection via
    browser TLS/HTTP2 fingerprint impersonation — plain `requests` gets blocked with a 403)
  - yaml

## Usage

  - create a sensor for each product you want to track in a configuration.yaml file, for example:
  - e.g for tracking the price of a Ugreen NAS server on idealo : 
      - sensor.idealo_ugreen_dxp2800

  a __product.yaml__ file with the products to monitor, for example:
  ```yaml
        products:
          - id: ugreen_dxp2800
            name: "UGREEN NASync DXP2800"
            url: "https://www.idealo.fr/prix/205479003/ugreen-nasync-dxp2800.html"
            target_price: 300.00
  ```  

  Use `curl_cffi` (impersonating a browser) to fetch the idealo.fr web page and bs4 to scrap the
  best total price and seller name from it, then store them in the sensor attributes.
  You can also store the price history in a sqlite database for further analysis.

## References

- [Github Pyscript](https://github.com/custom-components/pyscript)
