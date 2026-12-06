"""Telugu-first text for Panta Vikraya Niradharana.

Every user-facing string on the main pages lives here, once per language.
Rules followed:
  * Telugu ("te") is the default; English ("en") is the alternative.
  * Plain, everyday Telugu (క్వింటా, హమాలీ, కిరాయి, చేతికి వచ్చే డబ్బు) rather than formal or technical terms.
  * Data values (market names, variety labels, grades) are never translated. District names are shown
    in their official English spelling, with the Telugu name added beside it in Telugu mode.
  * Numbers are formatted by the same function in both languages, so they never differ.
"""
import pandas as pd

LANGS = ("te", "en")
DEFAULT_LANG = "te"
LANG_NAMES = {"te": "తెలుగు", "en": "English"}

TEXT = {
    # ---------- app frame and navigation ----------
    "app_name": {"te": "పంట విక్రయ నిర్ధారణ", "en": "Panta Vikraya Niradharana"},
    "app_subtitle": {"te": "ఆంధ్రప్రదేశ్ వరి ధరల సహాయకుడు", "en": "Andhra Pradesh Paddy Price Assistant"},
    "lang_label": {"te": "భాష", "en": "Language"},
    "nav_home": {"te": "హోమ్", "en": "Home"},
    "nav_farmer": {"te": "రైతు", "en": "Farmer"},
    "nav_trader": {"te": "వ్యాపారి", "en": "Trader"},
    "nav_prices": {"te": "మార్కెట్ ధరలు", "en": "Market Prices"},
    "nav_about": {"te": "యాప్ & సమాచార మూలాలు", "en": "About & Data Sources"},
    "nav_section_main": {"te": "పంట విక్రయ నిర్ధారణ", "en": "Panta Vikraya Niradharana"},
    "nav_section_advanced": {"te": "అధునాతన విశ్లేషణ (ఇంగ్లీష్‌లో)", "en": "Advanced analysis"},
    "adv_overview": {"te": "ప్రాజెక్ట్ సారాంశం", "en": "Project overview"},
    "adv_explorer": {"te": "ధరల చరిత్ర (వివరంగా)", "en": "Historical price explorer"},
    "adv_seasonal": {"te": "సీజన్ విశ్లేషణ", "en": "Seasonal analysis"},
    "adv_buysell": {"te": "గతంలో ఉత్తమ కొనుగోలు-అమ్మకం", "en": "Best past buy and sell"},
    "adv_farmer": {"te": "రైతు లెక్క (వివరంగా)", "en": "Detailed farmer calculator"},
    "adv_trader": {"te": "వ్యాపారి లెక్క (వివరంగా)", "en": "Detailed trader calculator"},
    "adv_forecast": {"te": "ధర అంచనా (ప్రయోగాత్మకం)", "en": "Price forecast (experimental)"},
    "adv_models": {"te": "మోడల్ పనితీరు", "en": "Model performance"},
    "adv_notice": {
        "te": "ఈ విభాగం సాంకేతిక విశ్లేషణ కోసం, ప్రస్తుతం ఇంగ్లీష్‌లో మాత్రమే ఉంది. ఇక్కడి ధర అంచనాలను నమ్మి "
              "నిర్ణయం తీసుకోవద్దు: పరీక్షల్లో, 'చివరి ధరే కొనసాగుతుంది' అనే సాధారణ అంచనా కంటే ఏ మోడల్ కూడా మెరుగ్గా లేదు.",
        "en": "Technical section. Do not treat the forecasts here as reliable predictions: in testing, no model "
              "did better than simply assuming the last recorded price stays the same."},

    # ---------- shared ----------
    "data_range": {"te": "ధరల సమాచారం {start} నుంచి {end} వరకు మాత్రమే ఉంది. ఇవి ఈ రోజు ధరలు కావు.",
                   "en": "Price records are available from {start} to {end} only. They are not today's prices."},
    "disclaimer": {"te": "ఇక్కడి లెక్కలన్నీ అంచనాలు మాత్రమే. భవిష్యత్తు ధరకు ఎలాంటి హామీ లేదు.",
                   "en": "All results are estimates. No future price is guaranteed."},
    "per_qtl": {"te": "క్వింటాకు", "en": "per quintal"},
    "yes": {"te": "అవును", "en": "Yes"},
    "no": {"te": "లేదు", "en": "No"},
    "lbl_district": {"te": "జిల్లా", "en": "District"},
    "lbl_market": {"te": "మార్కెట్", "en": "Market"},
    "lbl_variety": {"te": "వరి రకం", "en": "Paddy variety"},
    "lbl_grade": {"te": "గ్రేడు (నాణ్యత)", "en": "Grade (quality)"},
    "examples_note": {"te": "ముందే నింపిన ఖర్చులు ఉదాహరణలు మాత్రమే. మీ సొంత ఖర్చులు రాయండి.",
                      "en": "The pre-filled costs are examples only. Replace them with your own costs."},
    "more_costs": {"te": "మరిన్ని ఖర్చులు (అవసరమైతే)", "en": "More costs (optional)"},
    "lbl_loss": {"te": "తేమ / బరువు తగ్గుదల (నెలకు %)", "en": "Weight / moisture loss (% per month)"},
    "lbl_interest": {"te": "వడ్డీ (సంవత్సరానికి %)", "en": "Interest (% per year)"},
    "help_interest": {"te": "అప్పుపై కట్టే వడ్డీ, లేదా డబ్బు ఇప్పుడే వస్తే దానిపై వచ్చే వడ్డీ.",
                      "en": "Interest you keep paying on a loan, or what the money would earn if you had it today."},
    "how_calc": {"te": "లెక్క ఎలా చేశాం", "en": "How this was calculated"},
    "risks_title": {"te": "గమనించాల్సిన ప్రమాదాలు, అంచనాలు", "en": "Important risks and assumptions"},
    "generic_variety": {"te": "'{variety}' అనేది సాధారణ పేరు. ఇందులో వేర్వేరు రకాలు, నాణ్యతలు కలిసి ఉండొచ్చు.",
                        "en": "'{variety}' is a general label. It can mix different kinds and qualities of paddy."},
    "few_records": {"te": "ఈ ఎంపికకు {n} రికార్డులు మాత్రమే ఉన్నాయి. జాగ్రత్తగా చూడండి.",
                    "en": "Only {n} records exist for this choice. Treat them with care."},
    "stale_record": {"te": "ఈ ఎంపికకు చివరి రికార్డు, మొత్తం సమాచారంలో చివరి తేదీ కంటే {days} రోజులు పాతది.",
                     "en": "The latest record for this choice is {days} days older than the newest data."},
    "last_record": {"te": "ఈ మార్కెట్‌లో చివరిగా నమోదైన సాధారణ ధర: క్వింటాకు {price} ({date}). ఇది పాత సమాచారం, ఈ రోజు ధర కాదు.",
                    "en": "Last recorded modal price at this market: {price} per quintal on {date}. This is past data, not today's price."},
    "err_no_data": {"te": "ఈ ఎంపికకు ధరల సమాచారం లేదు. వేరే మార్కెట్ లేదా రకం ఎంచుకోండి.",
                    "en": "No price records for this choice. Choose another market or variety."},
    "err_fix_first": {"te": "పై తప్పులు సరిచేస్తే ఫలితం కనిపిస్తుంది.", "en": "Fix the problems above to see the result."},

    # ---------- home ----------
    "home_intro": {"te": "మీ ధాన్యం ఇప్పుడే అమ్మాలా, ఆగి అమ్మాలా? కొని వేరే చోట అమ్మితే లాభమా? ఖర్చులన్నీ కలిపి లెక్క వేసి చూడండి.",
                   "en": "Should you sell your paddy now or wait? Will buying here and selling there pay? Work it out with all your costs."},
    "home_farmer_desc": {"te": "ఇప్పుడే అమ్మాలా, ఆగాలా?", "en": "Sell now or wait?"},
    "home_trader_desc": {"te": "కొని అమ్మితే లాభమా, నష్టమా?", "en": "Buy and resell: profit or loss?"},
    "home_prices_desc": {"te": "గత మార్కెట్ ధరలు చూడండి", "en": "See past market prices"},
    "home_about_desc": {"te": "సమాచారం ఎక్కడి నుంచి వచ్చింది", "en": "Where the data comes from"},
    "home_choose": {"te": "మీరు ఎవరు?", "en": "Who are you?"},
    "home_start": {"te": "మొదలుపెట్టండి →", "en": "Start →"},
    "home_more": {"te": "ఇంకా", "en": "More"},

    # ---------- farmer ----------
    "f_title": {"te": "రైతు: ఇప్పుడే అమ్మాలా, ఆగాలా?", "en": "Farmer: sell now or wait?"},
    "f_intro": {"te": "6 చిన్న దశలు. మీ సొంత వివరాలు నింపి, చివరలో 'లెక్కించండి' నొక్కండి.",
                "en": "Six short steps. Fill in your own details, then press 'Calculate'."},
    "f_step1": {"te": "1. జిల్లా, మార్కెట్, వరి రకం", "en": "1. District, market and paddy variety"},
    "f_step2": {"te": "2. మీ దగ్గర ఎంత ధాన్యం ఉంది?", "en": "2. How much paddy do you have?"},
    "f_step3": {"te": "3. ఈ రోజు మీకు చెప్పిన ధర", "en": "3. Price offered to you today"},
    "f_step4": {"te": "4. మీ ఖర్చులు", "en": "4. Your costs"},
    "f_step5": {"te": "5. ఎన్ని రోజులు ఆగగలరు?", "en": "5. How many days can you wait?"},
    "f_step6": {"te": "6. మీ పరిస్థితి", "en": "6. Your situation"},
    "lbl_qty": {"te": "ధాన్యం (క్వింటాళ్లు)", "en": "Harvested quantity (quintals)"},
    "help_qty": {"te": "1 క్వింటా = 100 కిలోలు", "en": "1 quintal = 100 kg"},
    "lbl_price_today": {"te": "ఈ రోజు ధర (₹, క్వింటాకు)", "en": "Today's price (₹ per quintal)"},
    "help_price_today": {"te": "మార్కెట్‌లో లేదా వ్యాపారి మీకు ఈ రోజు చెప్పిన ధర రాయండి. ముందే ఉన్న సంఖ్య పాత రికార్డు నుంచి వచ్చింది.",
                         "en": "Enter the price a buyer or market offered you today. The pre-filled number comes from the last record."},
    "lbl_storage": {"te": "నిల్వ ఖర్చు (₹, క్వింటాకు నెలకు)", "en": "Storage cost (₹ per quintal per month)"},
    "lbl_transport": {"te": "రవాణా / కిరాయి ఖర్చు (₹, క్వింటాకు)", "en": "Transport cost (₹ per quintal)"},
    "lbl_handling": {"te": "హమాలీ / ఎత్తుడు-దించుడు ఖర్చు (₹, క్వింటాకు)", "en": "Handling / loading cost (₹ per quintal)"},
    "lbl_other_wait": {"te": "ఆగితే అయ్యే ఇతర ఖర్చులు (మొత్తం ₹)", "en": "Other costs if you wait (total ₹)"},
    "help_other_wait": {"te": "ఉదా: ఎండబెట్టడం, పురుగు మందు, కాపలా", "en": "For example: drying, pest control, guarding"},
    "lbl_quality": {"te": "తర్వాత నాణ్యత తగ్గితే ధరలో కోత (%)", "en": "Price cut if quality drops later (%)"},
    "same_trip_note": {"te": "రవాణా, హమాలీ ఖర్చులు ఇప్పుడు అమ్మినా, తర్వాత అమ్మినా ఒకటే అని లెక్కిస్తాం.",
                       "en": "Transport and handling are counted the same whether you sell now or later."},
    "lbl_days": {"te": "ఆగగలిగే రోజులు", "en": "Days you can wait"},
    "lbl_expected": {"te": "అప్పటికి మీరు ఆశించే ధర (₹, క్వింటాకు), తెలిస్తేనే", "en": "Price you expect then (₹ per quintal), optional"},
    "help_expected": {"te": "ఇది మీ సొంత అంచనా. తెలియకపోతే ఖాళీగా వదలండి. ఈ యాప్ ధరను ఊహించి చెప్పదు.",
                      "en": "Your own guess. Leave it empty if you don't know. This app does not predict prices."},
    "q_storage": {"te": "ధాన్యం దాచడానికి సురక్షితమైన, పొడి స్థలం ఉందా?", "en": "Do you have safe, dry storage?"},
    "q_cash": {"te": "మీకు డబ్బు వెంటనే అవసరమా?", "en": "Do you urgently need the money?"},
    "btn_calc": {"te": "లెక్కించండి", "en": "Calculate"},
    "result_title": {"te": "మీ ఫలితం (అంచనా)", "en": "Your result (estimate)"},
    "m_now": {"te": "ఇప్పుడే అమ్మితే చేతికి వచ్చేది", "en": "Net amount if sold today"},
    "m_later_exp": {"te": "{days} రోజుల తర్వాత అమ్మితే (మీరు ఆశించే ధరతో)", "en": "Net amount if sold after {days} days (at your expected price)"},
    "m_later_same": {"te": "{days} రోజుల తర్వాత అమ్మితే (ధర మారకపోతే)", "en": "Net amount if sold after {days} days (if the price stays the same)"},
    "m_be": {"te": "ఆగితే కనీసం రావాల్సిన ధర (క్వింటాకు)", "en": "Break-even later price (per quintal)"},
    "m_wait_cost": {"te": "ఆగడం వల్ల అదనపు ఖర్చు", "en": "Extra cost of waiting"},
    "m_diff": {"te": "రెండింటి మధ్య తేడా (తర్వాత − ఇప్పుడు)", "en": "Difference (later − today)"},
    "f_exp_now": {"te": "ఇప్పుడే అమ్మితే: {qty} క్వింటాళ్లు × {price} = {gross}. రవాణా, హమాలీ {costs} తీసేస్తే చేతికి {net}.",
                  "en": "Sell today: {qty} quintals × {price} = {gross}. Minus transport and handling {costs} = {net} in hand."},
    "f_exp_wait": {"te": "{days} రోజులు ఆగితే అదనపు ఖర్చులు: నిల్వ {storage}, వడ్డీ {interest}, ఇతర ఖర్చులు {other}, "
                         "బరువు/నాణ్యత నష్టం {loss}. ధర మారకపోతే మొత్తం {total} తక్కువ వస్తుంది.",
                   "en": "Waiting {days} days adds: storage {storage}, interest {interest}, other costs {other}, "
                         "weight/quality loss {loss}. If the price does not change, you get {total} less."},
    "f_exp_be": {"te": "ఆగడం లాభం కావాలంటే, {days} రోజుల తర్వాత ధర క్వింటాకు కనీసం {be} ఉండాలి. ఇది ఈ రోజు ధర కంటే {up} ఎక్కువ.",
                 "en": "For waiting to pay, the price after {days} days must be at least {be} per quintal. That is {up} more than today."},
    "f_exp_later": {"te": "మీరు ఆశించే ధర {exp} తో: బరువు తగ్గిన తర్వాత {sellable} క్వింటాళ్లు అమ్మగలరు. ఖర్చులు తీసేస్తే చేతికి {net}.",
                    "en": "At your expected price of {exp}: after weight loss you can sell {sellable} quintals. After costs, {net} in hand."},
    "sit_no_storage": {"te": "సురక్షితమైన నిల్వ లేకపోతే, ఆగితే ధాన్యం పాడయ్యే లేదా తగ్గిపోయే ప్రమాదం ఉంది. మీ పరిస్థితికి ఇప్పుడే అమ్మడం సురక్షితం.",
                       "en": "Without safe storage, waiting risks spoiled or lost grain. For your situation, selling now is the safer choice."},
    "sit_needs_cash": {"te": "మీకు డబ్బు వెంటనే అవసరం కాబట్టి, ఆగితే ఇబ్బంది పడొచ్చు. ఇప్పుడే అమ్మడం, లేదా కొంత భాగం ఇప్పుడే అమ్మడం గురించి ఆలోచించండి.",
                       "en": "You need the money now, so waiting may cause hardship. Consider selling now, or selling part of it now."},
    "sit_no_wait": {"te": "మీరు 0 రోజులు ఎంచుకున్నారు. ఇప్పుడే అమ్మితే వచ్చే లెక్క మాత్రమే చూపిస్తున్నాం.",
                    "en": "You chose 0 days, so only the sell-today figures are shown."},
    "sit_no_price_view": {"te": "మీరు ఆశించే ధర ఇవ్వలేదు. ఆగడం లాభం కావాలంటే ధర కనీసం {be} కి పెరగాలి. ధర పెరుగుతుందో లేదో ఈ యాప్ చెప్పలేదు.",
                          "en": "You gave no expected price. Waiting pays only if the price rises to at least {be}. This app cannot tell you whether it will."},
    "sit_below": {"te": "మీరు ఆశించే ధర {exp}, కనీసం రావాల్సిన ధర {be} కంటే తక్కువ. ఈ ధరతో ఆగితే {amount} తక్కువ వస్తుంది.",
                  "en": "Your expected price of {exp} is below the break-even price of {be}. At that price, waiting gives you {amount} less."},
    "sit_above": {"te": "మీరు ఆశించే ధర {exp} నిజంగా వస్తే, ఆగితే {amount} ఎక్కువ రావచ్చు. కానీ ధర తగ్గే ప్రమాదం కూడా ఉంది; ఆ ధరకు హామీ లేదు.",
                  "en": "If your expected price of {exp} really comes, waiting could give you {amount} more. But prices can also fall; that price is not guaranteed."},
    "f_risk_1": {"te": "భవిష్యత్తు ధరకు ఎలాంటి హామీ లేదు. ధర తగ్గొచ్చు కూడా.", "en": "No future price is guaranteed. Prices can also fall."},
    "f_risk_2": {"te": "'ఆశించే ధర' మీ సొంత అంచనా. ఈ యాప్ ధరను ఊహించి చెప్పదు.",
                 "en": "The expected price is your own guess. This app does not predict prices."},
    "f_risk_3": {"te": "ఖర్చులు మీరు రాసినవే (మార్చకపోతే ఉదాహరణ సంఖ్యలు).",
                 "en": "Costs are the numbers you entered (or the example numbers, if you did not change them)."},
    "f_risk_4": {"te": "నిల్వలో తేమ, పురుగులు, ఎలుకల వల్ల ధాన్యం బరువు, నాణ్యత తగ్గొచ్చు.",
                 "en": "Stored paddy can lose weight and quality from moisture, pests and rats."},
    "f_risk_msp": {"te": "ప్రభుత్వ కొనుగోలు: కనీస మద్దతు ధర (MSP) {season}: Common {common}, Grade A {grade_a} (క్వింటాకు; మూలం: {source}). "
                         "అర్హత, తేమ నిబంధనలు మీ రైతు సేవా కేంద్రం (RSK) లో అడిగి తెలుసుకోండి.",
                   "en": "Government procurement: Minimum Support Price (MSP) {season}: Common {common}, Grade A {grade_a} "
                         "(per quintal; source: {source}). Check eligibility and moisture rules at your Rythu Seva Kendra (RSK)."},
    "msp_src_news": {"te": "వార్తా కథనం", "en": "news report"},
    "msp_src_pib": {"te": "PIB, భారత ప్రభుత్వం", "en": "PIB, Government of India"},
    "err_qty": {"te": "ధాన్యం పరిమాణం 0 కంటే ఎక్కువ ఉండాలి.", "en": "Quantity must be more than 0."},
    "err_price_today": {"te": "ఈ రోజు ధర రాయండి (0 కంటే ఎక్కువ).", "en": "Enter today's price (more than 0)."},
    "err_expected": {"te": "ఆశించే ధర 0 కంటే ఎక్కువ ఉండాలి, లేదా ఖాళీగా వదలండి.",
                     "en": "The expected price must be more than 0, or left empty."},

    # ---------- trader ----------
    "t_title": {"te": "వ్యాపారి: కొని అమ్మితే లాభమా?", "en": "Trader: buy and resell, profit or loss?"},
    "t_intro": {"te": "అన్ని ఖర్చులు కలిపి లెక్కిస్తేనే నిజమైన లాభం తెలుస్తుంది.",
                "en": "You only see the real profit when every cost is counted."},
    "t_step1": {"te": "1. కొనే మార్కెట్", "en": "1. Buying market"},
    "t_step2": {"te": "2. అమ్మే మార్కెట్", "en": "2. Selling market"},
    "t_step3": {"te": "3. వరి రకం, పరిమాణం", "en": "3. Paddy variety and quantity"},
    "t_step4": {"te": "4. కొనుగోలు ధర", "en": "4. Purchase price"},
    "t_step5": {"te": "5. అమ్మే ధర (మీ అంచనా)", "en": "5. Expected selling price"},
    "t_step6": {"te": "6. ఖర్చులు", "en": "6. Costs"},
    "lbl_t_qty": {"te": "పరిమాణం (క్వింటాళ్లు)", "en": "Quantity (quintals)"},
    "lbl_purchase": {"te": "కొనుగోలు ధర (₹, క్వింటాకు)", "en": "Purchase price (₹ per quintal)"},
    "lbl_sell": {"te": "అమ్మే ధర (₹, క్వింటాకు)", "en": "Expected selling price (₹ per quintal)"},
    "t_recorded": {"te": "{market} లో {variety} చివరి నమోదు ధర: {price} ({date}). ఇది ఈ రోజు ధర కాదు.",
                   "en": "Last recorded {variety} price at {market}: {price} on {date}. This is not today's price."},
    "t_no_record": {"te": "{market} లో {variety} ధర రికార్డు లేదు. మీకు తెలిసిన ధర రాయండి.",
                    "en": "No {variety} price record at {market}. Enter the price you know."},
    "t_same_market": {"te": "కొనే మార్కెట్, అమ్మే మార్కెట్ ఒకటే. అదే మార్కెట్‌లో నిల్వ చేసి అమ్మే లెక్కగా చూపిస్తున్నాం.",
                      "en": "Buying and selling market are the same. This is treated as buying, storing and selling in one market."},
    "lbl_t_transport": {"te": "రవాణా / కిరాయి (₹, క్వింటాకు)", "en": "Transport (₹ per quintal)"},
    "lbl_t_loading": {"te": "ఎక్కించడం, దించడం హమాలీ (₹, క్వింటాకు)", "en": "Loading and unloading (₹ per quintal)"},
    "lbl_t_storage": {"te": "నిల్వ ఖర్చు (₹, క్వింటాకు నెలకు)", "en": "Storage (₹ per quintal per month)"},
    "lbl_t_days": {"te": "నిల్వ రోజులు", "en": "Storage days"},
    "lbl_t_other": {"te": "ఇతర ఖర్చులు (మొత్తం ₹)", "en": "Other costs (total ₹)"},
    "help_t_other": {"te": "ఉదా: గోనె సంచులు, తూకం, కూలీ", "en": "For example: gunny bags, weighing, labour"},
    "lbl_fee": {"te": "మార్కెట్ ఫీజు / కమీషన్ (కొనుగోలు విలువపై %)", "en": "Market fee / commission (% of purchase value)"},
    "lbl_confirm": {"te": "నా ఖర్చులన్నీ (రవాణా, హమాలీ, కమీషన్, ఇతరాలు) రాశాను",
                    "en": "I have entered all my costs (transport, loading, commission, others)"},
    "m_purchase": {"te": "మొత్తం కొనుగోలు ఖర్చు", "en": "Total purchase cost"},
    "m_expenses": {"te": "మొత్తం అదనపు ఖర్చులు", "en": "Total additional expenses"},
    "m_revenue": {"te": "అమ్మితే వచ్చే మొత్తం (అంచనా)", "en": "Expected revenue"},
    "m_t_be": {"te": "నష్టం రాని కనీస అమ్మకం ధర (క్వింటాకు)", "en": "Break-even selling price (per quintal)"},
    "m_profit": {"te": "అంచనా లాభం", "en": "Estimated profit"},
    "m_loss": {"te": "అంచనా నష్టం", "en": "Estimated loss"},
    "m_unconfirmed": {"te": "అంచనా తేడా (ఖర్చులు నిర్ధారించలేదు)", "en": "Estimated difference (costs not confirmed)"},
    "m_per_qtl": {"te": "క్వింటాకు లాభం / నష్టం", "en": "Profit or loss per quintal"},
    "t_msg_loss": {"te": "ఈ ధరలు, ఖర్చులతో ఈ వ్యాపారంలో నష్టం వస్తుంది (లేదా లాభం-నష్టం రెండూ లేవు).",
                   "en": "At these prices and costs, this deal loses money (or only breaks even)."},
    "t_msg_profit": {"te": "మీరు రాసిన ఖర్చులన్నీ కలిపినా లాభం కనిపిస్తోంది. కానీ మీరు అనుకున్న ధరకు నిజంగా అమ్మగలిగితేనే.",
                     "en": "After all the costs you entered, this shows a profit, but only if you really sell at your expected price."},
    "t_msg_unconfirmed": {"te": "ఖర్చులన్నీ రాశారని మీరు నిర్ధారించలేదు. అందుకే దీన్ని లాభం అని చూపడం లేదు. పై పెట్టెలో టిక్ చేయండి.",
                          "en": "You have not confirmed that all costs are entered, so this is not shown as a profit. Tick the box above."},
    "t_exp_purchase": {"te": "కొనుగోలు: {qty} క్వింటాళ్లు × {pp} = {purchase}", "en": "Purchase: {qty} quintals × {pp} = {purchase}"},
    "t_exp_costs": {"te": "అదనపు ఖర్చులు: రవాణా {transport} + హమాలీ {handling} + నిల్వ {storage} + మార్కెట్ ఫీజు {fee} + వడ్డీ {interest} + ఇతర {other} = {total}",
                    "en": "Additional expenses: transport {transport} + loading {handling} + storage {storage} + market fee {fee} + interest {interest} + other {other} = {total}"},
    "t_exp_sale": {"te": "అమ్మకం: {sellable} క్వింటాళ్లు (బరువు తగ్గిన తర్వాత) × {sp} = {revenue}",
                   "en": "Sale: {sellable} quintals (after weight loss) × {sp} = {revenue}"},
    "t_exp_profit": {"te": "లాభం / నష్టం = అమ్మకం {revenue} − కొనుగోలు {purchase} − అదనపు ఖర్చులు {total} = {profit}",
                     "en": "Profit or loss = sale {revenue} − purchase {purchase} − additional expenses {total} = {profit}"},
    "t_exp_be": {"te": "కనీస అమ్మకం ధర = (కొనుగోలు + అదనపు ఖర్చులు) ÷ అమ్మగలిగే క్వింటాళ్లు = {be}",
                 "en": "Break-even selling price = (purchase + additional expenses) ÷ quintals you can sell = {be}"},
    "t_risk_1": {"te": "అమ్మే ధర మీ అంచనా మాత్రమే. దానికి హామీ లేదు.", "en": "The selling price is your own estimate. It is not guaranteed."},
    "t_risk_2": {"te": "రెండు మార్కెట్ల మధ్య ధర తేడాకు నాణ్యత, తేమ తేడా కారణం కావచ్చు. కొనే ముందు సరుకు చూడండి.",
                 "en": "A price gap between markets may come from quality or moisture differences. Inspect the lot before buying."},
    "t_risk_3": {"te": "చూపిన రికార్డు ధరలు పాతవి. ఈ రోజు ధరలు అడిగి తెలుసుకోండి.",
                 "en": "Recorded prices shown here are past data. Get today's quotes."},
    "err_purchase": {"te": "కొనుగోలు ధర రాయండి (0 కంటే ఎక్కువ).", "en": "Enter the purchase price (more than 0)."},
    "err_sell": {"te": "అమ్మే ధర రాయండి (0 కంటే ఎక్కువ).", "en": "Enter the expected selling price (more than 0)."},

    # ---------- market prices ----------
    "mp_title": {"te": "మార్కెట్ ధరలు", "en": "Market Prices"},
    "mp_intro": {"te": "గతంలో నమోదైన ధరలు (క్వింటాకు ₹). ఇవి ఈ రోజు ధరలు కావు.",
                 "en": "Past recorded prices (₹ per quintal). These are not today's prices."},
    "mp_selection_range": {"te": "ఈ ఎంపికకు సమాచారం: {start} నుంచి {end} వరకు, {n} రికార్డులు.",
                           "en": "Data for this choice: {start} to {end}, {n} records."},
    "mp_latest": {"te": "చివరి నమోదు: {date}", "en": "Latest record: {date}"},
    "m_min": {"te": "కనిష్ఠ ధర", "en": "Minimum price"},
    "m_max": {"te": "గరిష్ఠ ధర", "en": "Maximum price"},
    "m_modal": {"te": "సాధారణ ధర (మోడల్)", "en": "Modal price"},
    "help_modal": {"te": "ఆ రోజు ఎక్కువ అమ్మకాలు జరిగిన ధర.", "en": "The price at which most trade happened that day."},
    "mp_period": {"te": "అందుబాటులో ఉన్న మొత్తం కాలంలో", "en": "Over the whole available period"},
    "m_lowest": {"te": "అతి తక్కువ ధర", "en": "Lowest price"},
    "m_highest": {"te": "అతి ఎక్కువ ధర", "en": "Highest price"},
    "m_avg_modal": {"te": "సగటు సాధారణ ధర", "en": "Average modal price"},
    "mp_chart": {"te": "ధరల మార్పు (క్వింటాకు ₹)", "en": "Price over time (₹ per quintal)"},
    "mp_recent": {"te": "ఇటీవలి రికార్డులు", "en": "Recent records"},
    "col_date": {"te": "తేదీ", "en": "Date"},
    "col_min": {"te": "కనిష్ఠ", "en": "Minimum"},
    "col_max": {"te": "గరిష్ఠ", "en": "Maximum"},
    "col_modal": {"te": "సాధారణ (మోడల్)", "en": "Modal"},
    "col_age": {"te": "ఎన్ని రోజుల క్రితం", "en": "Days old"},
    "mp_compare": {"te": "ఇతర మార్కెట్లతో పోల్చండి", "en": "Compare with other markets"},
    "mp_compare_note": {"te": "ఒకే రకం, ఒకే గ్రేడు; చివరి 7 రోజుల్లో ధర ఉన్న మార్కెట్లు మాత్రమే. ధర తేడాకు నాణ్యత తేడా కారణం కావచ్చు.",
                        "en": "Same variety and grade; only markets with a price in the last 7 days of the data. Price gaps may reflect quality."},
    "mp_compare_none": {"te": "పోల్చడానికి ఇటీవలి ధరలు ఉన్న మార్కెట్లు లేవు.", "en": "No markets have recent prices to compare."},
    "mp_your_market": {"te": "మీ మార్కెట్", "en": "Your market"},

    # ---------- about ----------
    "ab_title": {"te": "యాప్ గురించి & సమాచార మూలాలు", "en": "About & Data Sources"},
    "ab_what": {"te": "పంట విక్రయ నిర్ధారణ ఆంధ్రప్రదేశ్ రైతులు, వ్యాపారులు లెక్కలు వేసుకోవడానికి సాయం చేస్తుంది: ఇప్పుడే అమ్మాలా ఆగాలా, "
                      "కొని అమ్మితే లాభమా, గత మార్కెట్ ధరలు ఎలా ఉన్నాయి. ఇది సలహాదారు కాదు; తుది నిర్ణయం మీదే.",
                "en": "Panta Vikraya Niradharana helps Andhra Pradesh farmers and traders do the sums: sell now or wait, whether buying "
                      "and reselling pays, and what past market prices were. It is not an adviser; the final decision is yours."},
    "ab_data_h": {"te": "ధరల సమాచారం", "en": "Price data"},
    "ab_data_1": {"te": "మూలం: AGMARKNET (Directorate of Marketing & Inspection, భారత ప్రభుత్వం), data.gov.in ద్వారా, Government Open Data License – India కింద.",
                  "en": "Source: AGMARKNET (Directorate of Marketing & Inspection, Government of India), via data.gov.in, under the Government Open Data License – India."},
    "ab_data_2": {"te": "మూడు పబ్లిక్ GitHub కాపీల నుంచి తీసుకున్నాం. AGMARKNET తో నేరుగా సరిచూడలేదు.",
                  "en": "Taken from three public GitHub copies of that feed. Not checked directly against AGMARKNET."},
    "ab_data_3": {"te": "{records} రికార్డులు, {districts} జిల్లాలు, {markets} మార్కెట్లు, {start} నుంచి {end} వరకు.",
                  "en": "{records} records, {districts} districts, {markets} markets, from {start} to {end}."},
    "ab_data_4": {"te": "2006–2025 పాత సమాచారం ఇంకా లోడ్ కాలేదు. అందుకే ఏ నెలలో అమ్మితే మంచిదో ఈ యాప్ చెప్పలేదు.",
                  "en": "The 2006–2025 history is not loaded yet, so the app cannot say which month is usually best to sell."},
    "ab_data_5": {"te": "ఈ యాప్ ఏ ధరనూ కల్పించదు. చూపే ప్రతి ధర నిజమైన రికార్డు నుంచే.",
                  "en": "The app never invents prices. Every price shown comes from a real record."},
    "ab_fc_h": {"te": "ధర అంచనాల గురించి", "en": "About price forecasts"},
    "ab_fc_1": {"te": "7, 15 రోజుల ధర అంచనా మోడళ్లను పరీక్షించాం. 'చివరి ధరే కొనసాగుతుంది' అనే సాధారణ అంచనా కంటే ఏ మోడల్ కూడా తగినంత మెరుగ్గా లేదు.",
                "en": "We tested 7-day and 15-day price forecasting models. None did clearly better than simply assuming the last recorded price stays the same."},
    "ab_fc_2": {"te": "ఆ సాధారణ అంచనాలో సగటు తప్పు: 7 రోజులకు క్వింటాకు {mae7}, 15 రోజులకు {mae15}. 30, 60 రోజుల అంచనాలు ఇవ్వడం లేదు.",
                "en": "Average error of that simple assumption: {mae7} per quintal at 7 days, {mae15} at 15 days. No 30 or 60 day forecasts are given."},
    "ab_fc_3": {"te": "అందుకే రైతు, వ్యాపారి పేజీల్లో ధర అంచనాలు వాడలేదు. సాంకేతిక వివరాలు 'అధునాతన విశ్లేషణ' విభాగంలో ఉన్నాయి.",
                "en": "That is why the Farmer and Trader pages use no forecasts. Technical details are in the 'Advanced analysis' section."},
    "ab_msp_h": {"te": "కనీస మద్దతు ధర (MSP)", "en": "Minimum Support Price (MSP)"},
    "ab_msp_note": {"te": "అధికారిక ప్రకటనల్లో చూసిన సంవత్సరాలు మాత్రమే. 2026-27 విలువ వార్తా కథనం నుంచి.",
                    "en": "Only years seen in official releases. The 2026-27 value is from a news report."},
    "col_season": {"te": "మార్కెటింగ్ సీజన్", "en": "Marketing season"},
    "col_common": {"te": "Common (₹/క్వింటా)", "en": "Common (₹/quintal)"},
    "col_grade_a": {"te": "Grade A (₹/క్వింటా)", "en": "Grade A (₹/quintal)"},
    "col_source": {"te": "మూలం", "en": "Source"},
    "ab_lang_h": {"te": "భాష", "en": "Language"},
    "ab_lang": {"te": "పైన 'తెలుగు | English' తో భాష మార్చుకోవచ్చు. మార్కెట్, రకం పేర్లు అధికారిక రికార్డుల్లో ఉన్నట్టే చూపిస్తాం; జిల్లా పేర్ల పక్కన తెలుగు పేరు ఉంటుంది.",
                "en": "Switch language with the Telugu / English choice at the top. Market and variety names are shown exactly as in official records."},
    "ab_links_h": {"te": "లింకులు", "en": "Links"},
}

# Official English district spellings (as in the data) -> Telugu names. The English form is always kept.
DISTRICT_TE = {
    "Anakapally": "అనకాపల్లి", "Ananthapuramu": "అనంతపురం", "Bapatla": "బాపట్ల", "Chittor": "చిత్తూరు",
    "Dr.B.R.A.Konaseema": "డా. బి.ఆర్. అంబేద్కర్ కోనసీమ", "East Godavari": "తూర్పు గోదావరి", "Eluru": "ఏలూరు",
    "Guntur": "గుంటూరు", "Kakinada": "కాకినాడ", "Krishna": "కృష్ణా", "NTR": "ఎన్టీఆర్", "Nandyal": "నంద్యాల",
    "Palnadu": "పల్నాడు", "Parvathipuram Manyam": "పార్వతీపురం మన్యం", "Polavaram": "పోలవరం", "Prakasam": "ప్రకాశం",
    "SPSR Nellore": "శ్రీ పొట్టి శ్రీరాములు నెల్లూరు", "Sri Sathya Sai": "శ్రీ సత్యసాయి", "Srikakulam": "శ్రీకాకుళం",
    "Tirupathi": "తిరుపతి", "Vijayanagaram": "విజయనగరం", "Visakhapatnam": "విశాఖపట్నం",
    "West Godavari": "పశ్చిమ గోదావరి", "YSR Kadapa": "వైఎస్ఆర్ కడప", "Kurnool": "కర్నూలు",
    "Annamayya": "అన్నమయ్య", "Alluri Sitharama Raju": "అల్లూరి సీతారామరాజు",
}

MONTHS = {"te": ["జనవరి", "ఫిబ్రవరి", "మార్చి", "ఏప్రిల్", "మే", "జూన్", "జూలై", "ఆగస్టు", "సెప్టెంబర్", "అక్టోబర్", "నవంబర్", "డిసెంబర్"],
          "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]}


def text(key: str, lang: str, **values) -> str:
    """Look up one string. Unknown keys raise KeyError so missing translations fail tests loudly."""
    entry = TEXT[key]
    return entry[lang if lang in LANGS else DEFAULT_LANG].format(**values)


def district_label(name: str, lang: str) -> str:
    """Telugu mode: 'గుంటూరు (Guntur)'. The official English spelling is always visible."""
    te = DISTRICT_TE.get(name)
    return f"{te} ({name})" if lang == "te" and te else name


def date_label(value, lang: str) -> str:
    d = pd.Timestamp(value)
    return f"{d.day} {MONTHS[lang if lang in LANGS else DEFAULT_LANG][d.month - 1]} {d.year}"


def inr(amount: float, symbol: bool = True) -> str:
    """Indian digit grouping (2,30,000), whole rupees, identical in both languages. Negative values start with '-'."""
    if amount is None or pd.isna(amount):
        return "–"     # not recorded (one source gives only the modal price)
    value = int(round(float(amount)))
    sign, digits = ("-" if value < 0 else ""), str(abs(value))
    if len(digits) > 3:
        head, tail = digits[:-3], digits[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        digits = ",".join(([head] if head else []) + groups + [tail])
    return f"{sign}{'₹' if symbol else ''}{digits}"


def signed_inr(amount: float) -> str:
    """'+₹1,200' or '-₹1,200' (Streamlit reads a metric delta's colour from its first character)."""
    if amount is None or pd.isna(amount):
        return "–"
    return ("+" if round(amount) > 0 else "") + inr(amount)


def qty(value: float) -> str:
    """Quantities: up to two decimals, trailing zeros removed."""
    return f"{float(value):,.2f}".rstrip("0").rstrip(".")


# ====================================================================== branding, accounts, saving (Dec 2026)
COMPANY = "Satyam Computers"     # company name is a proper name: never translated

TEXT.update({
    "developed_by": {"te": f"రూపొందించినవారు: {COMPANY}", "en": f"Developed by {COMPANY}"},
    "nav_login": {"te": "లాగిన్ / నమోదు", "en": "Login / Register"},
    "nav_dashboard": {"te": "నా ఖాతా", "en": "My account"},

    # farmer headline
    "verdict_title": {"te": "మీ లెక్కల ప్రకారం", "en": "Based on your numbers"},
    "v_sell_now": {"te": "ఇప్పుడే అమ్మడం మేలు", "en": "Selling now looks better"},
    "v_consider_wait": {"te": "ఆగడం పరిశీలించవచ్చు (హామీ లేదు)", "en": "You could consider waiting (no guarantee)"},
    "v_need_price": {"te": "ధర {be} దాటితేనే ఆగడం లాభం", "en": "Waiting pays only if the price goes above {be}"},
    "sv_net_later": {"te": "ఆగితే చేతికి వచ్చేది (అంచనా)", "en": "Net amount if you wait (estimate)"},

    # trader
    "t_same_market": {"te": "కొనే మార్కెట్, అమ్మే మార్కెట్ ఒకటే. ఇది రెండు మార్కెట్ల మధ్య రవాణాతో వచ్చే అవకాశం కాదు. "
                            "అదే మార్కెట్‌లో కొని, (నిల్వ చేసి) మళ్లీ అమ్మే లెక్కగా మాత్రమే చూడండి.",
                      "en": "The buying and selling market are the same. This is not a transport-based opportunity between "
                            "two markets. Read it only as buying, (storing) and reselling in the same market."},
    "tag_recorded": {"te": "📗 నమోదైన మార్కెట్ ధర (AGMARKNET, {date}). ఈ రోజు ధర కాదు.",
                     "en": "📗 Recorded market price (AGMARKNET, {date}). Not today's price."},
    "tag_estimate": {"te": "✏️ ఇక్కడ రాసే ధర మీ అంచనా, ధృవీకరించిన ధర కాదు.",
                     "en": "✏️ The price you type here is your estimate, not a verified price."},
    "t_headline_profit": {"te": "అంచనా లాభం {amount}", "en": "Estimated profit {amount}"},
    "t_headline_loss": {"te": "అంచనా నష్టం {amount}", "en": "Estimated loss {amount}"},
    "t_headline_unconfirmed": {"te": "అంచనా తేడా {amount} (ఖర్చులు నిర్ధారించలేదు)",
                               "en": "Estimated difference {amount} (costs not confirmed)"},
    "t_headline_per_qtl": {"te": "క్వింటాకు {amount}", "en": "{amount} per quintal"},
    "sv_profit": {"te": "అంచనా లాభం / నష్టం", "en": "Estimated profit / loss"},

    # saving
    "save_title": {"te": "ఈ లెక్కను దాచుకోండి", "en": "Save this calculation"},
    "save_login_needed": {"te": "లెక్కలు దాచుకోవాలంటే లాగిన్ అవ్వండి. లాగిన్ లేకుండా కూడా లెక్కలు వేసుకోవచ్చు.",
                          "en": "Log in to save calculations. You can use the calculators without logging in."},
    "save_unavailable": {"te": "ఈ సర్వర్‌లో లాగిన్ ఇంకా ఏర్పాటు కాలేదు, కాబట్టి లెక్కలు దాచుకోలేరు.",
                         "en": "Login is not set up on this server yet, so calculations cannot be saved."},
    "lbl_save_name": {"te": "పేరు", "en": "Name"},
    "btn_save": {"te": "దాచు", "en": "Save"},
    "saved_ok": {"te": "దాచాం. 'నా ఖాతా'లో చూడవచ్చు.", "en": "Saved. You can find it under 'My account'."},

    # login / registration
    "acc_title": {"te": "లాగిన్ / కొత్తగా నమోదు", "en": "Login / Register"},
    "acc_optional": {"te": "లాగిన్ తప్పనిసరి కాదు. ధరలు, లెక్కలు అందరూ వాడుకోవచ్చు. లెక్కలు దాచుకోవడానికి, మీ మార్కెట్లు గుర్తుంచుకోవడానికి మాత్రమే లాగిన్ అవసరం.",
                     "en": "Login is optional. Everyone can use prices and calculators. Log in only to save calculations and remember your markets."},
    "acc_disabled": {"te": "ఈ సర్వర్‌లో లాగిన్ ఇంకా ఏర్పాటు కాలేదు. అన్ని లెక్కలు, ధరలు లాగిన్ లేకుండానే వాడుకోవచ్చు.",
                     "en": "Login is not set up on this server yet. All calculators and prices work without logging in."},
    "acc_admin_problem": {"te": "యాప్ నిర్వాహకుడికి గమనిక: లాగిన్ సెట్టింగ్‌లో సమస్య ఉంది ({problem}). docs/SETUP_ACCOUNTS.md చూడండి.",
                          "en": "Note for the app owner: the login settings have a problem ({problem}). See docs/SETUP_ACCOUNTS.md."},
    "dev_banner": {"te": "అభివృద్ధి మోడ్ (పరీక్ష కోసం మాత్రమే): SMS పంపడం లేదు, కోడ్ ఇక్కడే చూపిస్తాం. నిజమైన వాడుకదారులకు దీన్ని వాడవద్దు.",
                   "en": "DEVELOPMENT MODE (testing only): no SMS is sent and the code is shown here. Do not use with real users."},
    "dev_code": {"te": "పరీక్ష కోడ్: {code}", "en": "Test code: {code}"},
    "mode_login": {"te": "లాగిన్ (ఇప్పటికే నమోదైనవారు)", "en": "Login (already registered)"},
    "mode_register": {"te": "కొత్తగా నమోదు", "en": "New registration"},
    "lbl_phone": {"te": "మొబైల్ నంబర్ (+91)", "en": "Mobile number (+91)"},
    "help_phone": {"te": "10 అంకెల నంబర్. దానికి OTP కోడ్ SMS వస్తుంది.", "en": "10-digit number. An OTP code will be sent to it by SMS."},
    "sms_notice": {"te": "కొనసాగితే, కోడ్ పంపడానికి మాత్రమే మీ నంబర్‌ను మా SMS సేవకు ఇస్తాం.",
                   "en": "If you continue, your number is given to our SMS provider only to send the code."},
    "btn_send_otp": {"te": "OTP పంపండి", "en": "Send OTP"},
    "otp_sent": {"te": "{phone} కి OTP పంపాం.", "en": "OTP sent to {phone}."},
    "lbl_otp": {"te": "OTP కోడ్", "en": "OTP code"},
    "btn_verify": {"te": "నిర్ధారించండి", "en": "Verify"},
    "btn_resend": {"te": "OTP మళ్లీ పంపండి", "en": "Resend OTP"},
    "resend_wait": {"te": "{seconds} సెకన్ల తర్వాత మళ్లీ పంపవచ్చు.", "en": "You can resend in {seconds} seconds."},
    "btn_change_number": {"te": "నంబర్ మార్చండి", "en": "Change number"},
    "reg_title": {"te": "మీ వివరాలు", "en": "Your details"},
    "lbl_full_name": {"te": "పూర్తి పేరు", "en": "Full name"},
    "lbl_user_type": {"te": "మీరు", "en": "You are a"},
    "type_farmer": {"te": "రైతు", "en": "Farmer"},
    "type_trader": {"te": "వ్యాపారి", "en": "Trader"},
    "lbl_pref_lang": {"te": "ఇష్టమైన భాష", "en": "Preferred language"},
    "lbl_village": {"te": "గ్రామం (ఇష్టమైతేనే)", "en": "Village (optional)"},
    "privacy_title": {"te": "గోప్యత, అనుమతి", "en": "Privacy and consent"},
    "privacy_1": {"te": "మేము దాచేవి: మీ పేరు, ధృవీకరించిన మొబైల్ నంబర్, రైతు/వ్యాపారి, జిల్లా, భాష, గ్రామం (ఇస్తే), మీరు దాచిన లెక్కలు, మార్కెట్లు, హెచ్చరికల ఎంపికలు.",
                  "en": "What we keep: your name, verified mobile number, farmer/trader, district, language, village (if given), and the calculations, markets and alert choices you save."},
    "privacy_2": {"te": "ఆధార్, PAN, బ్యాంక్ వివరాలు, పత్రాలు అడగం.", "en": "We never ask for Aadhaar, PAN, bank details or documents."},
    "privacy_3": {"te": "మీ సమాచారం అమ్మం. కోడ్ పంపే SMS సేవ, డేటా దాచే Supabase సేవ తప్ప ఎవరికీ ఇవ్వం.",
                  "en": "We do not sell your data. It is shared only with the SMS provider that sends your code and with Supabase, which stores the data."},
    "privacy_4": {"te": "మీ ఖాతాను, సమాచారాన్ని ఎప్పుడైనా 'నా ఖాతా' పేజీలో పూర్తిగా తొలగించుకోవచ్చు.",
                  "en": "You can delete your account and all your data at any time on the 'My account' page."},
    "lbl_consent": {"te": "పై గోప్యత నిబంధనలు చదివాను, అంగీకరిస్తున్నాను", "en": "I have read and agree to the privacy terms above"},
    "btn_register": {"te": "నమోదు పూర్తి చేయండి", "en": "Complete registration"},
    "welcome": {"te": "స్వాగతం, {name}!", "en": "Welcome, {name}!"},
    "already_registered": {"te": "ఈ నంబర్ ఇప్పటికే నమోదై ఉంది. లాగిన్ చేశాం.", "en": "This number is already registered. You are now logged in."},
    "logged_in_as": {"te": "{phone} తో లాగిన్ అయ్యారు.", "en": "Logged in as {phone}."},
    "logged_in_flash": {"te": "లాగిన్ అయ్యారు.", "en": "You are logged in."},
    "registered_flash": {"te": "నమోదు పూర్తయింది. స్వాగతం!", "en": "Registration complete. Welcome!"},
    "go_dashboard": {"te": "నా ఖాతాకు వెళ్లండి →", "en": "Go to my account →"},
    "go_login": {"te": "లాగిన్ / నమోదు →", "en": "Login / Register →"},

    # account errors (codes from src/accounts/errors.py)
    "err_invalid_phone": {"te": "సరైన 10 అంకెల భారతీయ మొబైల్ నంబర్ రాయండి (6, 7, 8 లేదా 9తో మొదలవ్వాలి).",
                          "en": "Enter a valid 10-digit Indian mobile number (starting with 6, 7, 8 or 9)."},
    "err_not_registered": {"te": "ఈ నంబర్ నమోదు కాలేదు. 'కొత్తగా నమోదు' ఎంచుకోండి.", "en": "This number is not registered. Choose 'New registration'."},
    "err_invalid_otp": {"te": "కోడ్ తప్పు. మళ్లీ ప్రయత్నించండి.", "en": "Wrong code. Please try again."},
    "err_expired_otp": {"te": "కోడ్ గడువు ముగిసింది. కొత్త కోడ్ తీసుకోండి.", "en": "The code has expired. Request a new one."},
    "err_invalid_or_expired_otp": {"te": "కోడ్ తప్పు లేదా గడువు ముగిసింది. చూసి మళ్లీ రాయండి, లేదా కొత్త కోడ్ తీసుకోండి.",
                                   "en": "The code is wrong or has expired. Check it, or request a new code."},
    "err_no_code_sent": {"te": "ముందు OTP పంపండి.", "en": "Send an OTP first."},
    "err_cooldown": {"te": "కొద్దిసేపు ఆగండి: {seconds} సెకన్ల తర్వాత మళ్లీ పంపవచ్చు.", "en": "Please wait {seconds} seconds before requesting another code."},
    "err_hourly_limit": {"te": "ఈ నంబర్‌కు గంటలో చాలా కోడ్‌లు అడిగారు. {minutes} నిమిషాల తర్వాత ప్రయత్నించండి.",
                         "en": "Too many codes were requested for this number. Try again in {minutes} minutes."},
    "err_too_many_attempts": {"te": "తప్పు కోడ్ చాలాసార్లు రాశారు. కొత్త కోడ్ తీసుకోండి.", "en": "Too many wrong attempts. Request a new code."},
    "err_rate_limited": {"te": "ఇప్పుడు చాలా అభ్యర్థనలు వచ్చాయి. కొద్ది నిమిషాల తర్వాత ప్రయత్నించండి.",
                         "en": "Too many requests right now. Please try again in a few minutes."},
    "err_not_configured": {"te": "SMS సేవ ఇంకా ఏర్పాటు కాలేదు. తర్వాత ప్రయత్నించండి.", "en": "SMS sending is not set up yet. Please try later."},
    "err_network": {"te": "సర్వర్‌ను చేరలేకపోయాం. ఇంటర్నెట్ చూసి మళ్లీ ప్రయత్నించండి.", "en": "Could not reach the server. Check your internet and try again."},
    "err_session_expired": {"te": "మీ లాగిన్ గడువు ముగిసింది. మళ్లీ లాగిన్ అవ్వండి.", "en": "Your login has expired. Please log in again."},
    "err_provider_error": {"te": "ఏదో తప్పు జరిగింది. కొద్దిసేపటి తర్వాత ప్రయత్నించండి.", "en": "Something went wrong. Please try again shortly."},
    "err_invalid_input": {"te": "కొన్ని వివరాలు సరిగా లేవు. చూసి మళ్లీ ప్రయత్నించండి.", "en": "Some details are not valid. Please check and try again."},
    "err_limit_reached": {"te": "గరిష్ఠ సంఖ్యకు చేరుకున్నారు. పాతవి కొన్ని తొలగించండి.", "en": "You have reached the maximum. Delete some old ones first."},
    "err_name_required": {"te": "మీ పేరు రాయండి.", "en": "Enter your name."},
    "err_consent_required": {"te": "నమోదుకు గోప్యత అనుమతి అవసరం.", "en": "You need to agree to the privacy terms to register."},
    "err_otp_format": {"te": "SMS లో వచ్చిన 6 అంకెల కోడ్ రాయండి.", "en": "Enter the 6-digit code from the SMS."},

    # my account
    "db_title": {"te": "నా ఖాతా", "en": "My account"},
    "db_hello": {"te": "నమస్తే, {name}", "en": "Hello, {name}"},
    "db_need_login": {"te": "ఈ పేజీ చూడాలంటే లాగిన్ అవ్వండి.", "en": "Log in to see this page."},
    "tab_profile": {"te": "ప్రొఫైల్", "en": "Profile"},
    "tab_markets": {"te": "నా మార్కెట్లు", "en": "My markets"},
    "tab_saved": {"te": "దాచిన లెక్కలు", "en": "Saved calculations"},
    "tab_alerts": {"te": "ధర హెచ్చరికలు", "en": "Price alerts"},
    "tab_account": {"te": "ఖాతా", "en": "Account"},
    "lbl_phone_verified": {"te": "ధృవీకరించిన మొబైల్", "en": "Verified mobile"},
    "btn_update_profile": {"te": "మార్పులు దాచు", "en": "Save changes"},
    "profile_saved": {"te": "ప్రొఫైల్ మార్చాం.", "en": "Profile updated."},
    "mk_intro_farmer": {"te": "మీరు తరచూ అమ్మే మార్కెట్లు చేర్చండి. రైతు పేజీలో మొదటిది ముందే ఎంచుకుని ఉంటుంది.",
                        "en": "Add the markets you usually sell in. The Farmer page will pre-select the first one."},
    "mk_intro_trader": {"te": "మీరు కొనే, అమ్మే మార్కెట్లు చేర్చండి. వ్యాపారి పేజీలో ఇవి ముందే ఎంచుకుని ఉంటాయి.",
                        "en": "Add your usual buying and selling markets. The Trader page will pre-select them."},
    "lbl_role": {"te": "దేనికి", "en": "Used for"},
    "role_any": {"te": "సాధారణం", "en": "General"},
    "role_buy": {"te": "కొనుగోలు", "en": "Buying"},
    "role_sell": {"te": "అమ్మకం", "en": "Selling"},
    "lbl_any_variety": {"te": "ఏ రకమైనా", "en": "Any variety"},
    "btn_add": {"te": "చేర్చు", "en": "Add"},
    "btn_delete": {"te": "తొలగించు", "en": "Delete"},
    "mk_none": {"te": "ఇంకా మార్కెట్లు చేర్చలేదు.", "en": "No markets added yet."},
    "mk_added": {"te": "మార్కెట్ చేర్చాం.", "en": "Market added."},
    "sv_none": {"te": "ఇంకా లెక్కలు దాచలేదు. రైతు లేదా వ్యాపారి పేజీలో లెక్క వేసి 'దాచు' నొక్కండి.",
                "en": "No saved calculations yet. Do a calculation on the Farmer or Trader page and press 'Save'."},
    "sv_meta": {"te": "{date} న దాచారు · ధరల సమాచారం {asof} వరకు", "en": "Saved on {date} · price data up to {asof}"},
    "sv_inputs": {"te": "మీరు ఇచ్చిన వివరాలు", "en": "Your inputs"},
    "sv_note": {"te": "దాచిన లెక్క ఆ రోజు మీరు ఇచ్చిన సంఖ్యలతో వేసింది. ధరలు మారి ఉండొచ్చు.",
                "en": "A saved calculation used the numbers you gave on that day. Prices may have changed since."},
    "al_notice": {"te": "హెచ్చరికలు ఇంకా పంపడం మొదలుపెట్టలేదు. ఇప్పుడు మీ ఎంపికలు మాత్రమే దాచుకుంటాం. పంపడం మొదలైనప్పుడు, ధృవీకరించిన సమాచారం "
                        "(AGMARKNET ధరలు, ప్రభుత్వ ప్రకటనలు) మాత్రమే, మీరు అనుమతించిన మార్గంలోనే పంపుతాం.",
                  "en": "Alerts are not being sent yet. For now we only save your choices. When sending starts, only verified information "
                        "(AGMARKNET prices, official announcements) will be sent, and only by the channels you allowed."},
    "lbl_alert_type": {"te": "హెచ్చరిక రకం", "en": "Alert type"},
    "at_price_threshold": {"te": "ధర ఒక స్థాయి దాటితే", "en": "Price crosses a level"},
    "at_price_change": {"te": "ధర బాగా మారితే", "en": "Price changes a lot"},
    "at_msp_announcement": {"te": "కొత్త MSP ప్రకటన", "en": "New MSP announcement"},
    "at_procurement_update": {"te": "ప్రభుత్వ కొనుగోలు సమాచారం", "en": "Government procurement updates"},
    "lbl_direction": {"te": "ఎప్పుడు", "en": "When"},
    "dir_above": {"te": "ధర దీనికంటే పెరిగితే", "en": "Price goes above"},
    "dir_below": {"te": "ధర దీనికంటే తగ్గితే", "en": "Price goes below"},
    "lbl_threshold": {"te": "ధర (₹, క్వింటాకు)", "en": "Price (₹ per quintal)"},
    "lbl_change_pct": {"te": "మార్పు (%)", "en": "Change (%)"},
    "lbl_channel": {"te": "ఎలా తెలియజేయాలి", "en": "How to notify you"},
    "ch_in_app": {"te": "యాప్‌లోనే", "en": "In the app"},
    "ch_sms": {"te": "SMS ద్వారా", "en": "SMS"},
    "ch_whatsapp": {"te": "WhatsApp ద్వారా", "en": "WhatsApp"},
    "ch_email": {"te": "ఈమెయిల్ ద్వారా", "en": "Email"},
    "lbl_alert_consent": {"te": "ఈ మార్గంలో నాకు హెచ్చరికలు పంపడానికి అనుమతిస్తున్నాను (ఎప్పుడైనా తొలగించవచ్చు)",
                          "en": "I agree to receive these alerts by this channel (I can remove this at any time)"},
    "btn_save_alert": {"te": "హెచ్చరిక దాచు", "en": "Save alert"},
    "al_saved": {"te": "హెచ్చరిక దాచాం (ఇంకా పంపడం లేదు).", "en": "Alert saved (not being sent yet)."},
    "al_none": {"te": "ఇంకా హెచ్చరికలు లేవు.", "en": "No alerts yet."},
    "al_status": {"te": "స్థితి: దాచారు, ఇంకా పంపడం లేదు", "en": "Status: saved, not being sent yet"},
    "err_alert_consent": {"te": "ఈ మార్గానికి అనుమతి ఇవ్వండి.", "en": "Please give consent for this channel."},
    "btn_logout": {"te": "లాగ్ అవుట్", "en": "Log out"},
    "logged_out": {"te": "లాగ్ అవుట్ అయ్యారు.", "en": "You have logged out."},
    "del_title": {"te": "ఖాతా తొలగింపు", "en": "Delete account"},
    "del_warn": {"te": "మీ ఖాతా, ప్రొఫైల్, దాచిన లెక్కలు, మార్కెట్లు, హెచ్చరికలు శాశ్వతంగా తొలగిపోతాయి. తిరిగి పొందలేరు.",
                 "en": "Your account, profile, saved calculations, markets and alerts will be permanently deleted. This cannot be undone."},
    "del_confirm_label": {"te": "నిర్ధారించడానికి మీ మొబైల్ నంబర్ చివరి 4 అంకెలు రాయండి",
                          "en": "To confirm, type the last 4 digits of your mobile number"},
    "btn_delete_account": {"te": "నా ఖాతా శాశ్వతంగా తొలగించు", "en": "Permanently delete my account"},
    "account_deleted": {"te": "మీ ఖాతా తొలగించాం.", "en": "Your account has been deleted."},
    "err_confirm_digits": {"te": "చివరి 4 అంకెలు సరిపోలలేదు.", "en": "The last 4 digits do not match."},

    # about additions
    "ab_privacy_h": {"te": "గోప్యత", "en": "Privacy"},
    "ab_accounts": {"te": "లాగిన్ ఐచ్ఛికం. మొబైల్ OTP ను Supabase Auth ధృవీకరిస్తుంది; ఈ యాప్ OTP లు, పాస్‌వర్డ్‌లు దాచదు.",
                    "en": "Login is optional. Mobile OTPs are verified by Supabase Auth; this app never stores OTPs or passwords."},
    "ab_dev_h": {"te": "రూపకర్తలు", "en": "Developer"},
    "ab_developed": {"te": f"ఈ యాప్‌ను {COMPANY} రూపొందించింది.", "en": f"This application is developed by {COMPANY}."},
})
