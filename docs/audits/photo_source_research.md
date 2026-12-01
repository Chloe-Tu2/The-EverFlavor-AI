# Photo source research (Q3 image completion, phase 0, 2026-11-30)

43 countries have no verified dish photo and no cuisine photo. Their 84 dishes without a photo or a queued Wikidata image were looked up by two more routes to the same Wikimedia Commons files: the lead image of the dish's English Wikipedia article and the dish's Commons category (Wikidata P373). From `scripts/knowledge/photo_sources.py`; file information only, nothing downloaded.

**65** dishes have a candidate that passes the photo pipeline's rules (60 from the article lead image, 5 from the Commons category), reaching **27** of the 43 countries. They are queued in `data/knowledge/media/photo_source_candidates.json`; a person checks each photo by eye before the app shows it (planner, Q3).

## Queued, by country

| Country | Dish | Route | Licence | File |
|---|---:|---:|---:|---:|
| Angola | Moambe chicken | article lead image | CC BY-SA 4.0 | [Poulet_à_la_moambe.JPG](https://commons.wikimedia.org/wiki/File:Poulet_%C3%A0_la_moambe.JPG) |
| Armenia | Abgoosht | article lead image | Public domain | [Dizi.jpg](https://commons.wikimedia.org/wiki/File:Dizi.jpg) |
| Armenia | Eetch | article lead image | CC BY-SA 4.0 | [Armenian_Eech_in_Yerevan.jpg](https://commons.wikimedia.org/wiki/File:Armenian_Eech_in_Yerevan.jpg) |
| Armenia | Gata (food) | article lead image | CC BY 2.0 | [Suikerbrood_van_Geghard._-_Armenia_(2910350766).jpg](https://commons.wikimedia.org/wiki/File:Suikerbrood_van_Geghard._-_Armenia_(2910350766).jpg) |
| Armenia | Ghapama | article lead image | CC BY-SA 4.0 | [Ghapama_in_Sherep_Restaurant,_Yerevan.jpg](https://commons.wikimedia.org/wiki/File:Ghapama_in_Sherep_Restaurant,_Yerevan.jpg) |
| Armenia | Khorovats | article lead image | CC BY-SA 3.0 | [Barbecue_Armenian.jpg](https://commons.wikimedia.org/wiki/File:Barbecue_Armenian.jpg) |
| Armenia | Lula kebab | article lead image | CC BY-SA 4.0 | [Azerbaijani_lyulya_kebab.jpg](https://commons.wikimedia.org/wiki/File:Azerbaijani_lyulya_kebab.jpg) |
| Armenia | Matnakash | article lead image | CC BY-SA 4.0 | [Matnakash.JPG](https://commons.wikimedia.org/wiki/File:Matnakash.JPG) |
| Armenia | Nazook | article lead image | CC0 | [Fruit_nazook.jpg](https://commons.wikimedia.org/wiki/File:Fruit_nazook.jpg) |
| Armenia | Spas (soup) | article lead image | CC0 | [Armenian_Spas_Soup.jpg](https://commons.wikimedia.org/wiki/File:Armenian_Spas_Soup.jpg) |
| Armenia | Tjvjik (food) | article lead image | CC BY-SA 4.0 | [Tjvjik_tradicional.jpg](https://commons.wikimedia.org/wiki/File:Tjvjik_tradicional.jpg) |
| Armenia | Topik | article lead image | CC BY-SA 4.0 | [Starter_dish_in_Turkey.jpg](https://commons.wikimedia.org/wiki/File:Starter_dish_in_Turkey.jpg) |
| Austria | Beuschel | article lead image | CC BY-SA 4.0 | [Kalbsbeuschel_mit_Semmelknödel.jpg](https://commons.wikimedia.org/wiki/File:Kalbsbeuschel_mit_Semmelkn%C3%B6del.jpg) |
| Benin | Amiwo | article lead image | CC BY-SA 4.0 | [Un_plats_d'amiwo_au_poisson_au_benin.jpg](https://commons.wikimedia.org/wiki/File:Un_plats_d%27amiwo_au_poisson_au_benin.jpg) |
| Benin | Bomiwô | article lead image | CC BY 4.0 | [Bomiwo.jpg](https://commons.wikimedia.org/wiki/File:Bomiwo.jpg) |
| Botswana | Bogobe jwa lerotse | article lead image | CC BY-SA 4.0 | [A_man_cutting_lerotse_into_pieces_to_be_ready_for_cooking_(Domboshaba_Cultural_2017).jpg](https://commons.wikimedia.org/wiki/File:A_man_cutting_lerotse_into_pieces_to_be_ready_for_cooking_(Domboshaba_Cultural_2017).jpg) |
| Botswana | Seswaa | article lead image | CC BY-SA 4.0 | [Pounded_Beef_(Seswaa).jpg](https://commons.wikimedia.org/wiki/File:Pounded_Beef_(Seswaa).jpg) |
| Brunei | Nasi katok | article lead image | CC0 | [Nasi_Katok.jpg](https://commons.wikimedia.org/wiki/File:Nasi_Katok.jpg) |
| Central African Republic | Gnetum africanum | article lead image | CC BY-SA 2.5 | [Gnetum_africanum_MS_3428.jpg](https://commons.wikimedia.org/wiki/File:Gnetum_africanum_MS_3428.jpg) |
| Central African Republic | Maboké | article lead image | CC BY-SA 4.0 | [Maboké_3.jpg](https://commons.wikimedia.org/wiki/File:Mabok%C3%A9_3.jpg) |
| Guam | Guyuria | article lead image | CC BY-SA 4.0 | [Guyuria.jpg](https://commons.wikimedia.org/wiki/File:Guyuria.jpg) |
| Guam | Kalamai (dessert) | article lead image | CC BY-SA 4.0 | [Kalamai_(dessert).jpg](https://commons.wikimedia.org/wiki/File:Kalamai_(dessert).jpg) |
| Guam | Kelaguen | article lead image | CC BY 2.0 | [Kelaguen_1534_(14529937155).jpg](https://commons.wikimedia.org/wiki/File:Kelaguen_1534_(14529937155).jpg) |
| Guam | Roskette | article lead image | CC BY-SA 4.0 | [Rosketti.jpg](https://commons.wikimedia.org/wiki/File:Rosketti.jpg) |
| Honduras | Baleada | Commons category | CC BY 2.0 | [Baleada en Copán.jpg](https://commons.wikimedia.org/wiki/File:Baleada_en_Cop%C3%A1n.jpg) |
| Laos | Khao jee pâté | article lead image | CC BY-SA 4.0 | [Khao_ji_patte_breakfast.jpg](https://commons.wikimedia.org/wiki/File:Khao_ji_patte_breakfast.jpg) |
| Laos | Khao piak sen | article lead image | CC BY-SA 4.0 | [Khao_piak_sen.jpg](https://commons.wikimedia.org/wiki/File:Khao_piak_sen.jpg) |
| Laos | Khao poon | article lead image | CC BY-SA 4.0 | [Khao_poon.jpg](https://commons.wikimedia.org/wiki/File:Khao_poon.jpg) |
| Laos | Padaek | article lead image | CC0 | [Lao_fish_sauce.jpg](https://commons.wikimedia.org/wiki/File:Lao_fish_sauce.jpg) |
| Luxembourg | Bouneschlupp | article lead image | CC BY-SA 3.0 | [Bouneschlupp16.jpg](https://commons.wikimedia.org/wiki/File:Bouneschlupp16.jpg) |
| Luxembourg | Judd mat Gaardebounen | article lead image | CC BY-SA 3.0 | [JuddMatGaardebounen_Beer.JPG](https://commons.wikimedia.org/wiki/File:JuddMatGaardebounen_Beer.JPG) |
| Luxembourg | McRib | article lead image | Public domain | [McD-McRib.jpg](https://commons.wikimedia.org/wiki/File:McD-McRib.jpg) |
| Luxembourg | Verwurelter | article lead image | CC BY 4.0 | [Verwurelter.jpg](https://commons.wikimedia.org/wiki/File:Verwurelter.jpg) |
| Maldives | Garudhiya | article lead image | CC BY 4.0 | [Garudiya.jpg](https://commons.wikimedia.org/wiki/File:Garudiya.jpg) |
| Maldives | Gulha | article lead image | CC BY-SA 3.0 | [Maldivian_gulha33.JPG](https://commons.wikimedia.org/wiki/File:Maldivian_gulha33.JPG) |
| Maldives | Kandu kukulhu | article lead image | CC BY-SA 4.0 | [Maldivian_dish_-_Kandu_Kulkulhu_01.jpg](https://commons.wikimedia.org/wiki/File:Maldivian_dish_-_Kandu_Kulkulhu_01.jpg) |
| Maldives | Maldives fish | article lead image | CC BY-SA 3.0 | [Maldive_fish91.JPG](https://commons.wikimedia.org/wiki/File:Maldive_fish91.JPG) |
| Maldives | Mas huni | article lead image | CC BY-SA 3.0 | [Mas_huni-roshi087.JPG](https://commons.wikimedia.org/wiki/File:Mas_huni-roshi087.JPG) |
| Maldives | Mas riha | article lead image | CC BY-SA 3.0 | [Mas_riha_Maldives.jpg](https://commons.wikimedia.org/wiki/File:Mas_riha_Maldives.jpg) |
| Maldives | Rihaakuru | article lead image | Public domain | [Rihaakuru.JPEG](https://commons.wikimedia.org/wiki/File:Rihaakuru.JPEG) |
| Malta | Ftira | article lead image | CC BY-SA 4.0 | [Ftira_with_Tuna_in_Marsaxlokk_02.jpg](https://commons.wikimedia.org/wiki/File:Ftira_with_Tuna_in_Marsaxlokk_02.jpg) |
| Malta | Imqaret | article lead image | CC BY-SA 4.0 | [Homemade_Imqaret.jpg](https://commons.wikimedia.org/wiki/File:Homemade_Imqaret.jpg) |
| Malta | Kawlata | article lead image | CC BY-SA 4.0 | [Kawlata_with_veggies_and_pork_01.jpg](https://commons.wikimedia.org/wiki/File:Kawlata_with_veggies_and_pork_01.jpg) |
| Malta | Maltese bread | article lead image | CC BY-SA 4.0 | [Ħobż_Malti.jpg](https://commons.wikimedia.org/wiki/File:%C4%A6ob%C5%BC_Malti.jpg) |
| Malta | Pastizz | Commons category | CC BY-SA 4.0 | [Cheese pastizzi and Kinnie Nov 2014.JPG](https://commons.wikimedia.org/wiki/File:Cheese_pastizzi_and_Kinnie_Nov_2014.JPG) |
| Malta | Stuffat tal-Fenek | Commons category | CC BY-SA 2.0 | [Civet de lapin à Malte.jpg](https://commons.wikimedia.org/wiki/File:Civet_de_lapin_%C3%A0_Malte.jpg) |
| Mozambique | Matapa | article lead image | CC BY-SA 4.0 | [Matapa.jpg](https://commons.wikimedia.org/wiki/File:Matapa.jpg) |
| New Caledonia | Bougna | Commons category | CC BY-SA 4.0 | [Bougna traditionnel.jpg](https://commons.wikimedia.org/wiki/File:Bougna_traditionnel.jpg) |
| New Zealand | Mince on toast | article lead image | CC BY-SA 4.0 | [Mince_on_toast.jpg](https://commons.wikimedia.org/wiki/File:Mince_on_toast.jpg) |
| New Zealand | Street food | article lead image | CC BY-SA 3.0 | [StreetfoodNY.jpg](https://commons.wikimedia.org/wiki/File:StreetfoodNY.jpg) |
| Niger | Dambou | article lead image | CC BY-SA 4.0 | [Dambu.jpg](https://commons.wikimedia.org/wiki/File:Dambu.jpg) |
| Rwanda | Isombe | article lead image | CC BY-SA 4.0 | [ISOMBE.jpg](https://commons.wikimedia.org/wiki/File:ISOMBE.jpg) |
| Samoa | Poi (dessert) | article lead image | CC BY-SA 4.0 | [Mango_ka_shake.png](https://commons.wikimedia.org/wiki/File:Mango_ka_shake.png) |
| Saudi Arabia | Haneeth | article lead image | CC BY-SA 4.0 | [Overhead_view,_haneeth,_Marib_restaurant,_Springfield,_Virginia.jpg](https://commons.wikimedia.org/wiki/File:Overhead_view,_haneeth,_Marib_restaurant,_Springfield,_Virginia.jpg) |
| Somalia | Lahoh | article lead image | CC BY-SA 3.0 | [LahohS.jpg](https://commons.wikimedia.org/wiki/File:LahohS.jpg) |
| Somalia | Sabaayad | article lead image | CC BY-SA 4.0 | [Djiboutian_rice_(bariis)_and_fish_(kalluun),_Liver_(beerka)_with_vegetable_also_(Sabaayad)_pancakes.jpg](https://commons.wikimedia.org/wiki/File:Djiboutian_rice_(bariis)_and_fish_(kalluun),_Liver_(beerka)_with_vegetable_also_(Sabaayad)_pancakes.jpg) |
| South Sudan | Kisra | article lead image | CC BY-SA 4.0 | [Kisra_maker.jpeg](https://commons.wikimedia.org/wiki/File:Kisra_maker.jpeg) |
| South Sudan | Rolled flour porridge | Commons category | CC BY-SA 4.0 | [Des femmes qui font le tamissage du riz.jpg](https://commons.wikimedia.org/wiki/File:Des_femmes_qui_font_le_tamissage_du_riz.jpg) |
| Suriname | Pom (dish) | article lead image | CC BY-SA 3.0 | [Pom_gerecht.JPG](https://commons.wikimedia.org/wiki/File:Pom_gerecht.JPG) |
| The Gambia | Domoda | article lead image | CC BY-SA 4.0 | [Domoda_Senegal.jpg](https://commons.wikimedia.org/wiki/File:Domoda_Senegal.jpg) |
| Tonga | 'Ota 'ika | article lead image | CC BY 2.0 | [Poisson_cru_au_lait_de_coco.jpg](https://commons.wikimedia.org/wiki/File:Poisson_cru_au_lait_de_coco.jpg) |
| United Arab Emirates | Dubai chocolate | article lead image | CC BY 4.0 | [Dubai_chocolate_on_a_plate_02.jpg](https://commons.wikimedia.org/wiki/File:Dubai_chocolate_on_a_plate_02.jpg) |
| Uruguay | Bizcocho | article lead image | CC BY 3.0 | [Bizcocho-San_Isidro_(Madrid).JPG](https://commons.wikimedia.org/wiki/File:Bizcocho-San_Isidro_(Madrid).JPG) |
| Uruguay | Chajá | article lead image | CC BY-SA 4.0 | [Postres_uruguayos.jpg](https://commons.wikimedia.org/wiki/File:Postres_uruguayos.jpg) |
| Uruguay | Chivito (sandwich) | article lead image | CC BY-SA 3.0 | [Chivito1.jpg](https://commons.wikimedia.org/wiki/File:Chivito1.jpg) |

## Why candidates failed the rules

| Reason | Files |
|---|---:|
| the file is not on Commons | 15 |
| smaller than 400 px | 7 |
| not a photo | 3 |
| no author to credit | 3 |

## Countries still without a candidate

Andorra, Barbados, Belarus, Congo, Democratic Republic of the Congo, Dominica, Eritrea, Grenada, Guadeloupe, Mali, Marshall Islands, Northern Mariana Islands, Saint Lucia, Sierra Leone, Togo, Turkmenistan
