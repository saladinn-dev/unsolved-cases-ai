// Kurdistan Regional Boundaries, Bounding Boxes, and Geo-Fencing Data
// Used for map visualization and client-side geographic validation.

window.KURDISTAN_MAP_DATA = {
  regions: {
    bashur: {
      id: "bashur",
      name_ku: "باشووری کوردستان",
      name_en: "Southern Kurdistan",
      alias: "Iraqi Kurdistan",
      parent_state_ku: "عێراق",
      parent_state_en: "Iraq",
      color: "#f0525a",
      bbox: { min_lat: 34.0, max_lat: 37.45, min_lng: 41.2, max_lng: 46.4 },
      polygon: [
        [37.35, 42.6], [37.45, 43.4], [37.2, 44.5], [36.7, 45.1], [36.2, 45.5],
        [35.6, 46.3], [35.0, 46.2], [34.3, 45.5], [34.0, 45.1], [34.5, 44.4],
        [35.4, 43.8], [35.9, 42.8], [36.1, 41.5], [36.8, 41.6], [37.2, 42.2], [37.35, 42.6]
      ],
      cities: [
        "هەولێر", "سلێمانی", "دهۆک", "کەرکووک", "هەڵەبجە", "زاخۆ", "سۆران", "ڕانیە",
        "گەرمیان", "کەلار", "کفری", "چەمچەماڵ", "قەڵادزێ", "ئاکرێ", "کۆیە", "شنگال",
        "دەربەندیخان", "پێنجوێن", "سەیدسادق", "شێخان", "خانەقین", "مەخموور", "ئامێدی",
        "Erbil", "Sulaymaniyah", "Duhok", "Kirkuk", "Halabja", "Zakho", "Soran", "Ranya"
      ]
    },
    rojhelat: {
      id: "rojhelat",
      name_ku: "ڕۆژهەڵاتی کوردستان",
      name_en: "Eastern Kurdistan",
      alias: "Iranian Kurdistan / Rojhelat",
      parent_state_ku: "ئێران",
      parent_state_en: "Iran",
      color: "#e8962a",
      bbox: { min_lat: 32.5, max_lat: 39.5, min_lng: 44.0, max_lng: 48.6 },
      polygon: [
        [39.4, 44.3], [39.1, 45.1], [38.4, 45.3], [37.8, 45.7], [36.9, 46.8],
        [36.3, 47.4], [35.6, 47.9], [34.8, 47.6], [33.9, 47.4], [33.0, 47.8],
        [32.5, 47.3], [32.8, 46.4], [33.6, 45.9], [34.5, 45.6], [35.3, 46.0],
        [36.0, 45.6], [36.8, 45.1], [37.7, 44.5], [38.5, 44.3], [39.4, 44.3]
      ],
      cities: [
        "سنە", "مەهاباد", "کرماشان", "ئیلام", "ورمێ", "پیرانشار", "مەریوان", "بانە", "سەقز",
        "بۆکان", "شنۆ", "سەردەشت", "دیواندەرە", "قوروە", "بیجاڕ", "کامیاران", "پاوە", "جوانڕۆ",
        "Sanandaj", "Mahabad", "Kermanshah", "Ilam", "Urmia", "Piranshahr", "Marivan", "Baneh"
      ]
    },
    bakur: {
      id: "bakur",
      name_ku: "باکووری کوردستان",
      name_en: "Northern Kurdistan",
      alias: "Turkish Kurdistan / Bakur",
      parent_state_ku: "تورکیا",
      parent_state_en: "Turkey",
      color: "#f5b041",
      bbox: { min_lat: 36.8, max_lat: 41.5, min_lng: 37.0, max_lng: 44.8 },
      polygon: [
        [41.3, 43.1], [40.8, 44.1], [39.8, 44.6], [38.7, 44.5], [37.4, 44.7],
        [37.1, 43.8], [37.2, 42.4], [37.1, 41.3], [36.9, 39.5], [36.8, 38.3],
        [37.3, 37.2], [38.2, 37.6], [39.1, 38.8], [39.7, 39.4], [40.2, 41.2],
        [41.0, 42.4], [41.3, 43.1]
      ],
      cities: [
        "ئامەد", "دیاربەکر", "وان", "ماردین", "باتمان", "دەرسیم", "تونجەلی", "ڕحا", "ئورفا",
        "شڕنەخ", "جۆلەمێرگ", "ئاگری", "بەدلیس", "مووش", "جەزیرە", "گەڤەر", "بازید", "قەرس",
        "Diyarbakir", "Amed", "Van", "Mardin", "Batman", "Dersim", "Urfa", "Hakkari", "Agri"
      ]
    },
    rojava: {
      id: "rojava",
      name_ku: "ڕۆژئاوای کوردستان",
      name_en: "Western Kurdistan",
      alias: "Syrian Kurdistan / Rojava",
      parent_state_ku: "سوریا",
      parent_state_en: "Syria",
      color: "#ff8a90",
      bbox: { min_lat: 35.8, max_lat: 37.35, min_lng: 36.4, max_lng: 42.4 },
      polygon: [
        [37.3, 42.3], [37.1, 42.4], [36.6, 42.0], [36.1, 41.2], [36.0, 40.2],
        [36.3, 39.0], [36.7, 38.3], [36.6, 37.0], [36.4, 36.6], [36.8, 36.7],
        [36.9, 38.2], [37.0, 39.2], [37.1, 40.6], [37.2, 41.5], [37.3, 42.3]
      ],
      cities: [
        "قامیشلۆ", "قامیشلی", "کۆبانێ", "عەفرین", "حەسەکە", "دێرک", "سێری کانیێ", "سەرێکانی",
        "عاموودا", "رمێلان", "دێرباسیە", "تل تەمر", "گرێ سپی", "مەنبج", "شەهبا", "تل حەمیس",
        "Qamishli", "Kobani", "Afrin", "Hasakah", "Derik", "Sere Kaniye", "Amuda", "Tell Abyad"
      ]
    }
  }
};
