history_filename = "natural_increase_per_1000_2015_2025.csv"
# keep the original spelling of labels from the exports
direct_metadata = {
    "net_migration_per_1000": ("Migration directions", "net migration per 1000 population", "person"),
    "registered_unemployed_pct_working_age": ("Sex", "total", "%"),
    "regon_entities_per_10000": ("List", "entities entered in the REGON register per 10 thousand population", "-"),
    "new_private_entities_per_10000": ("List", "newly registered entities of the national economy in private sector per 10 thousand population", "-"),
    "deregistered_entities_per_10000": ("List", "entities unregistered from the REGON register per 10 thousand population", "-"),
    "floor_area_m2_per_resident": ("Indicators", "average useful floor area per 1 person", "m2"),
    "dwellings_per_1000": ("Indicators", "dwelling stocks per 1000 population", "-"),
    "social_assistance_beneficiaries_per_10000": ("Specification", "beneficiaries od social assistance pre 10 thousand population", "person"),
    "investment_expenditure_pln_per_resident": ("Indicators", "investment  expenditure", "PLN"),
    "own_revenue_pln_per_resident": ("Indicators", "own revenue", "PLN"),
    "total_revenue_pln_per_resident": ("Indicators", "grand total", "PLN"),
}
derived_metadata = {
    "working_age_pct": {"Age": "at working age", "Sex": "total"},
    "post_working_age_pct": {"Age": "at post-working age", "Sex": "total"},
    "doctor_consultations_per_resident": {"Types of advice": "number of doctors consultations"},
}
direct = {
    "population_density_per_km2": "Population density per 1km.csv",
    "net_migration_per_1000": "net migration per 1000 population.csv",
    "registered_unemployed_pct_working_age": "Registered unemployed as a share of working-age population.csv",
    "regon_entities_per_10000": "REGON registered entities per 10,000 inhabitants.csv",
    "new_private_entities_per_10000": "newly registered entities of the national economy in private sector per 10 thousand population.csv",
    "deregistered_entities_per_10000": "entities unregistered from the REGON register per 10 thousand population.csv",
    "floor_area_m2_per_resident": "average useful floor area per 1 person.csv",
    "dwellings_per_1000": "dwelling stocks per 1000 population.csv",
    "social_assistance_beneficiaries_per_10000": "Social assistance beneficiaries per 10,000 inhabitants.csv",
    "investment_expenditure_pln_per_resident": "gminas include cities with powiat status investment expenditure per capita.csv",
    "own_revenue_pln_per_resident": "Own-revenue gminas include cities with powiat status per capita.csv",
    "total_revenue_pln_per_resident": "Total gminas include cities with powiat status revenue per capita.csv",
}
employment_file = "Employed persons in the national economy by sex and place of residence (monthly data).csv"
derived = {
    "working_age_pct": ("Population at working age by sex.csv", 100, "person"),
    "post_working_age_pct": ("Post-working-age population share.csv", 100, "person"),
    "employed_residents_per_1000": (employment_file, 1000, "person"),
    "doctor_consultations_per_resident": ("number of doctors consultations.csv", 1, "-"),
}
network_filename = "Persons using systems in % of total population.csv"
network_types = {
    "water supply system": "water_users_pct",
    "sewage system": "sewerage_users_pct",
    "gas": "gas_users_pct",
}

population = "population_total_2024.csv"
natural = "natural_increase_per_1000_2024.csv"
density = "population_density_per_km2"
births = "natural_increase_per_1000"
doctor = "doctor_consultations_per_resident"
direct_metadata[density] = ("Indicators", "population per 1 km2", "person")
derived_metadata["employed_residents_per_1000"] = {
    "Mounth": "December", "Data coverage": "persons employed", "Sex": "total"
}
pop_labels = {"Locations": "total", "Domicile": "place of residence",
              "As of": "as of 31 December", "Sex": "total", "Measure Unit": "person"}
nat_labels = {"Live births and deaths": "natural increase per 1000 population", "Measure Unit": "-"}
# use display units that include the denominator
labels = {
    births: ("Natural increase", "per 1,000 residents"),
    density: ("Population density", "persons/km²"),
    "net_migration_per_1000": ("Net migration", "per 1,000 residents"),
    "registered_unemployed_pct_working_age": ("Registered unemployed", "% of working-age population"),
    "regon_entities_per_10000": ("Registered REGON entities", "per 10,000 residents"),
    "new_private_entities_per_10000": ("New private-sector entities", "per 10,000 residents"),
    "deregistered_entities_per_10000": ("Deregistered REGON entities", "per 10,000 residents"),
    "floor_area_m2_per_resident": ("Useful floor area", "m² per resident"),
    "dwellings_per_1000": ("Dwelling stock", "dwellings per 1,000 residents"),
    "social_assistance_beneficiaries_per_10000": ("Social assistance beneficiaries", "per 10,000 residents"),
    "investment_expenditure_pln_per_resident": ("Investment expenditure", "PLN per resident"),
    "own_revenue_pln_per_resident": ("Own revenue", "PLN per resident"),
    "total_revenue_pln_per_resident": ("Total revenue", "PLN per resident"),
    "working_age_pct": ("Working-age population", "% of residents"),
    "post_working_age_pct": ("Post-working-age population", "% of residents"),
    "water_users_pct": ("Water supply users", "% of residents"),
    "sewerage_users_pct": ("Sewerage users", "% of residents"),
    "gas_users_pct": ("Gas users", "% of residents"),
    "employed_residents_per_1000": ("Employed residents in December", "per 1,000 residents")
}
ids = {density: 60559, births: 450551, "new_private_entities_per_10000": 1548700}

# read the voivodeship from the first two digits
regions = {
    "02": "Dolnośląskie", "04": "Kujawsko-Pomorskie", "06": "Lubelskie",
    "08": "Lubuskie", "10": "Łódzkie", "12": "Małopolskie", "14": "Mazowieckie",
    "16": "Opolskie", "18": "Podkarpackie", "20": "Podlaskie", "22": "Pomorskie",
    "24": "Śląskie", "26": "Świętokrzyskie", "28": "Warmińsko-Mazurskie",
    "30": "Wielkopolskie", "32": "Zachodniopomorskie"
}
