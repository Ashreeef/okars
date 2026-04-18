SEARCH_QUERY = """
query SearchQuery($q: String, $filter: SearchFilterInput) {
  search(q: $q, filter: $filter) {
    announcements {
      data {
        ...AnnouncementContent
        smallDescription {
          specification {
            codename
          }
          valueText
        }
      }
      paginatorInfo {
        lastPage
        hasMorePages
      }
    }
  }
}

fragment AnnouncementContent on Announcement {
  id
  title
  slug
  createdAt: refreshedAt
  isFromStore
  hasDelivery
  likeCount
  description
  status
  cities {
    id
    name
    slug
    region {
      id
      name
      slug
    }
  }
  user {
    id
  }
  medias(size: SMALL) {
    mediaUrl
    mimeType
  }
  price
  pricePreview
  priceUnit
  priceType
  exchangeType
  category {
    id
    slug
  }
}
"""

DEFAULT_FILTER = {
    "categorySlug": "automobiles_vehicules",
    "origin": None,
    "connected": False,
    "delivery": None,
    "regionIds": [],
    "cityIds": [],
    "priceRange": [],
    "exchange": None,
    "hasPictures": False,
    "hasPrice": False,
    "priceUnit": None,
    "fields": [],
    "orderByField": {"field": "REFRESHED_AT"},
    "count": 48,
}
