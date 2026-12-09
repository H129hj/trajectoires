"""Le registre ne se réécrit jamais : chaque fichier garde l'empreinte publiée le jour du scellement."""
import hashlib

import pytest

from trajectoires.chemins import REGISTRY

SCEAUX = {
    "prereg_2026-12-09.json": "2c4022b473372853255dccf70be295ee69998a62d45a7a627731ccdd888bdc4d",
    "apophis_2029_scelle.json": "3d349597867c9ec2035dce0124bc782251912f93eef8b25a0af03f134ea5f2d4",
    "prereg_iter4_2026-12-09.json": "a7b8f4469747dd79e711766ca04e832ffa431cea9d68de6a17c729abfca055c8",
    "verdict_O3_iter4_2026-12-09.json": "24ca1dc1ae222d73919d68d8486737bc697b05cf39eb6030c889279a44cd532d",
    "lancement_O1_2026-12-09.json": "45efeff59741ea320655c3013031e92fcb77051f75f8cd695be5e4491983d3d7",
    "lancement_O1_correctif_2026-12-09.json": "157d31b0b42344b9dc8b7e49104fba331f254ff9f53a2940155092263303b412",
    "verdict_O1_2026-12-09.json": "f1c75fe8b6b1cde92eb7ce8373ddbb5544196cd88036e99fe3c90f108be254e7",
    "prereg_iter5_2026-12-09.json": "b321c53bd83b620a60cecc73d228cca7ae0a1b9ff44e37b4510439a6e248d20c",
    "prereg_validation_croisee_2026-12-09.json": "3195db012e5e7822d7d46ea4e4921ab45b15284637ed4ecab58518539af47408",
    "verdict_validation_croisee_2026-12-09.json": "74e572b38fe2dacde6571358c4a01157f6deb85b5d9a1d58ac3712f0f1655c9f",
    "prereg_yarkovsky_fin_arc_2026-12-09.json": "0a2605c951dc43c014410ada206046e0b029c7d2e41185c53fba6c2366b67870",
    "verdict_yarkovsky_fin_arc_2026-12-09.json": "8b9f0d2560f7b201a6a56d9646f8f7466a62803ed0ac815d7025832a8a2913a3",
    "verdict_iter5_T5ab_2026-12-09.json": "1c6bd289decefa768d39d68d4633949899a2c0c0d3462227ad814895552094db",
    "verdict_O3_2026-12-09.json": "9337edacb3a3f96c66ce6e6ee71bdc053eaae37a09e2aa9f47a5d80d977a38ae",
    "verdict_O1bis_2026-12-09.json": "4357146df65ff2e947bdeaf6348f28d5ee109c0a6c5fe4665bee08f51c3bc38f",
    "prereg_loi_precision_2026-12-09.json": "6d003e2afb379728baa21e1732b51d92d837d0504ac221e8fa780ae92dd2c3aa",
    "prereg_honnetete_2026-12-09.json": "e648614c9c0f7cb27d4ad08a2b245a6cb07202137f2b6beedf4439a4adec142b",
    "prereg_verite_independante_2026-12-09.json": "210af271fdf40b2003f694e3a7ea6a308aed70f65df8e590c9ceaf0246a86fd5",
    "verdict_verite_independante_2026-12-09.json": "b1f472ada01de0b5166a1365c11089c61ddc9ec4808b492f503219a961912eac",
    "loi_precision_scellee_2026-12-09.json": "4a2b2a5def36ff0acf7a1060b473f160c72a9be7113eb2a52830a880236e7673",
    "loi_precision_v2_scellee_2026-12-09.json": "6723dc79b244131e64b5be41dbb177d1fcb261030447cb8ef4290b9194276f79",
    "verdict_loi_precision_2026-12-09.json": "e85dec2740cf9da5b58237a6fbc161c2df39aef8305ad00be164c905d327d6d3",
    "additif_T1_2026-12-09.json": "e8557f787aa0807095ad235c870a119146a4085bf266676b88319d801ba65679",
    "prereg_replication_loi_2026-12-09.json": "c984ffa70fcdfb92eb93110c5a61db80621fcbd37535b4445d382fbe875a6b6f",
    "prereg_replication_loi_correctif_2026-12-09.json": "45d9fcfaf61d5d39dd9b57e102ac26aa030accee00adb1ecc79b47718abea0d7",
    "additif_audit_2026-12-09.json": "c4a80b7485a6552b4b8cba9149b02fd756ca785323e1c0f69751a3705e69aece",
    "verdict_honnetete_2026-12-09.json": "6c18b1c92a57426ffe5431f1fc938e4cad32b63992dcff149e2ec60046d16299",
    "additif_replication_reprise_2026-12-09.json": "cb81d609c7baea1df2fb2709af20977772aa95d7550112b1a97a41c88964f5aa",
    "verdict_replication_loi_2026-12-09.json": "b372c8fa1dacb519402cb38caf7c151572ad5ac399c032c7cc850bc644f6decb",
    "verdict_test_images_2026-12-09.json": "ec091c17d668aead61674443f3166d60b8d232736dc6d7f69ddc50ce3d195ad6",
    "prereg_orbite_pixels_2026-12-09.json": "1a5c4afca898e2ad89a8ea117b45b2ccb8a13041b49d9ce3025adfbb3f845009",
    "verdict_orbite_pixels_2026-12-09.json": "d1e33e2fec8de40056be6e3871d3d1a64cc03e465755fb1be21f2570ef332ce0",
    "additif_orbite_pixels_reprise_2026-12-09.json": "e2a3c988da20abbee222947dd054e654abc02518bd57bfe371562b7b0e0c26b7",
    "resultat_reprise_orbite_pixels_2026-12-09.json": "0a0762bf0ff9598ca20d2cb37307bba8114cba8955b4abdb4c681306f3b21c20",
    "additif_corrections_2026-12-09.json": "3e8fed3d11458da1d4f1075cc3b3d026de41840f7290168c4061b4fab4a30d17",
    "prereg_test_images_2026-12-09.json": "5f07081c65ecf0d117338cd6fa1ec694a035ab9726f859cf52c9d2835e605b91",
}


@pytest.mark.parametrize("nom,empreinte", SCEAUX.items())
def test_empreinte(nom, empreinte):
    assert hashlib.sha256((REGISTRY / nom).read_bytes()).hexdigest() == empreinte
