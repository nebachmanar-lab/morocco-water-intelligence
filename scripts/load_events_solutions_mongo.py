from pymongo import MongoClient

db = MongoClient("mongodb://localhost:27017")["water_mongo"]

events = [
    {"_id": "flood-safi-2025-12", "type": "flood", "period": "2025-12",
     "location": {"place": "Safi", "province": "Safi", "region": "Marrakech-Safi"},
     "facts": {"rain_mm": 60, "rain_duration_hours": 3, "deaths_at_least": 37,
               "context": "followed 2024, Morocco's hottest year on record"},
     "sources": [
         {"publisher": "Associated Press", "title": "Torrential rains and flash floods kill 37 in Moroccan city of Safi", "date": "2025-12"},
         {"publisher": "Hespress English", "title": "Safi floods followed intense rainfall that dumped 60 millimeters in three hours", "date": "2025-12-16"},
         {"publisher": "The National", "title": "Flash flooding claims at least 37 lives in Morocco", "date": "2025-12-15"}]},
    {"_id": "flood-ksar-el-kebir-2026", "type": "flood", "period": "2026-01/2026-02",
     "location": {"place": "Ksar El Kebir", "province": "Larache", "basin": "loukkos",
                  "related_dam_id": "oued_el_makhazine"},
     "facts": {"rain_mm_since_september_at_least": 600,
               "dam": "Oued El Makhazine", "dam_fill_pct_of_capacity": 146,
               "water_released_mm3_at_least": 372, "evacuated_people": 143164,
               "other_reported_figures": [
                   {"source": "AP headline", "evacuated_people": 140000},
                   {"source": "TimesLIVE, 2026-02-05", "evacuated_people_at_least": 108000}]},
     "sources": [
         {"publisher": "Associated Press", "title": "Morocco evacuates 140,000 people as torrential rains and dam releases trigger floods", "date": "2026-02-05"},
         {"publisher": "Hespress English", "title": "Ksar El Kebir after floods: Damage, measures and what's next", "date": "2026-01-30"},
         {"publisher": "TimesLIVE", "title": "Moroccans urged to leave flood-risk areas as evacuations exceed 108,000", "date": "2026-02-05"}]},
    {"_id": "drought-zagora-2025", "type": "drought", "period": "2025-05",
     "location": {"place": "Zagora province", "region": "Draa-Tafilalet",
                  "basin": "draa_oued_noun"},
     "facts": {"water_supply_gap_days": 17, "residents_protested": True,
               "water_quality_concern": "some residents say tap water is not safe to drink"},
     "sources": [
         {"publisher": "Hespress English", "title": "Villages in Zagora face 17-day water gaps as temperatures rise", "date": "2025-05-26"},
         {"publisher": "Associated Press", "title": "Water shortages parch Moroccan towns, prompt protests"}]},
]

solutions = [
    {"_id": "dam-agdez", "type": "new dam", "name": "Agdez dam",
     "in_operation_since": "2023-04", "purpose": "supply drinking water to Zagora",
     "location": {"province": "Zagora", "region": "Draa-Tafilalet"},
     "related_dam_id": "agdez",
     "sources": [{"publisher": "Morocco World News", "title": "Agdez Dam targets water scarcity in Draa-Tafilalet region", "date": "2024-09-03"}]},
    {"_id": "desalination", "type": "desalination", "name": "Sea water desalination",
     "plants": [
         {"city": "Safi", "planned_mm3_per_year": 30, "target_year": 2026},
         {"city": "El Jadida", "planned_mm3_per_year": 45, "target_year": 2026}],
     "sources": [{"publisher": "Atalayar", "date": "2023-07-06",
                  "url": "https://www.atalayar.com/en/articulo/economy-and-business/ocp-company-focuses-on-improving-moroccos-water-access-resources/20230706183612187882.html"}]},
    {"_id": "reuse-treated-water", "type": "water reuse", "name": "Reuse of treated used water",
     "description": "treated wastewater used again instead of fresh water",
     "sources": [{"publisher": "Project framing document"}]},
    {"_id": "drip-irrigation", "type": "efficient irrigation", "name": "Watering crops with less water",
     "description": "irrigation methods that save water in agriculture",
     "context": {"agriculture_share_of_water_consumption_pct": 87,
                 "source": "Hespress English"},
     "sources": [{"publisher": "Hespress English", "url": "https://en.hespress.com/67505-67505.html"},
                 {"publisher": "Project framing document"}]},
]

for name, docs in [("events", events), ("solutions", solutions)]:
    col = db[name]
    col.drop()
    col.insert_many(docs)
    col.create_index("type")
    print(name, col.count_documents({}), "documents")