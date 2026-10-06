#!/usr/bin/env python3
"""
generate_vocab_scripts.py
-------------------------
Vocabulaire 30개 페이지용 ElevenLabs TTS 스크립트 일괄 생성.

각 페이지당 1개 mp3 — 모든 카테고리 단어(0.5초 간격) → 1.5초 휴식
→ 10개 예문(1.0초 간격) 순서로 녹음.

사용법:
    cd ~/Documents/Claude/Projects/French\\ Books/My\\ first\\ French\\ 3.0/firstfrench-audio
    python3 generate_vocab_scripts.py
    # → scripts/vocab_*.txt 30개 생성

이후:
    for f in scripts/vocab_*.txt; do
        stem=$(basename "$f" .txt)
        python3 generate_audio.py "$stem"
    done
"""

import os
from pathlib import Path

SCRIPTS_DIR = Path("scripts")
SCRIPTS_DIR.mkdir(exist_ok=True)

VOICE_HEADER = "# voices: Vocab=warm-mother"

# ── 30개 페이지 데이터 ──────────────────────────────────────────
# 각 entry: (stem, title, words[], examples[])

VOCAB = {
    "vocab_corps": {
        "title": "Le Corps (신체부위)",
        "words": [
            "visage", "cheveux", "front", "sourcil", "œil", "yeux", "nez",
            "oreille", "bouche", "lèvre", "joue", "langue", "dent", "menton", "gorge",
            "épaule", "bras", "coude", "poitrine", "ventre", "nombril", "dos", "fesses", "main",
            "jambe", "cuisse", "genou", "mollet", "cheville", "pied", "orteil",
            "doigt", "paume", "ongle", "poignet",
        ],
        "examples": [
            "J'ai mal à la tête.",
            "Ferme les yeux !",
            "Lave-toi les mains.",
            "Elle a un beau visage.",
            "J'ai mal au ventre.",
            "Ouvre la bouche.",
            "Donne-moi la main.",
            "Il a les yeux bleus.",
            "Elle a mal au dos.",
            "Brossez-vous les dents.",
        ],
    },
    "vocab_famille": {
        "title": "La famille (가족)",
        "words": [
            "famille", "parents", "père", "mère", "fils", "fille", "frère", "sœur",
            "grands-parents", "grand-père", "grand-mère", "petit-fils", "petite-fille",
            "mari", "femme", "copain", "copine", "fiancé", "fiancée",
            "oncle", "tante", "cousin", "cousine", "neveu", "nièce",
            "bébé", "enfant", "beau-père", "belle-mère", "beau-frère", "belle-sœur",
            "célibataire", "marié", "divorcé", "veuf", "veuve",
        ],
        "examples": [
            "J'ai un frère et une sœur.",
            "Ma mère est professeur.",
            "Mes grands-parents habitent à la campagne.",
            "Mon mari travaille à Paris.",
            "Tu as un copain ?",
            "Mon oncle habite aux États-Unis.",
            "J'ai beaucoup de cousins.",
            "Ma belle-mère est très gentille.",
            "Elle est célibataire.",
            "Je suis marié et j'ai deux enfants.",
        ],
    },
    "vocab_jours": {
        "title": "Les jours et les mois (요일과 달)",
        "words": [
            "lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche",
            "aujourd'hui", "demain", "hier",
            "janvier", "février", "mars", "avril", "mai", "juin",
            "juillet", "août", "septembre", "octobre", "novembre", "décembre",
            "jour", "semaine", "mois", "an", "année", "date",
        ],
        "examples": [
            "Je travaille le dimanche.",
            "Mon anniversaire est en juin.",
            "Quel jour on est aujourd'hui ?",
            "Demain, c'est mardi.",
            "Je suis allé hier.",
            "Le 14 juillet est la fête nationale française.",
            "Je travaille cinq jours par semaine.",
            "Je pars en voyage le mois prochain.",
            "Elle est née en août.",
            "On se voit samedi.",
        ],
    },
    "vocab_couleurs": {
        "title": "Les Couleurs (색깔)",
        "words": [
            "rouge", "bleu", "bleue", "vert", "verte", "jaune", "noir", "noire",
            "blanc", "blanche", "gris", "grise", "rose",
            "orange", "violet", "violette", "marron", "beige", "turquoise",
            "doré", "dorée", "argenté", "argentée",
            "clair", "claire", "foncé", "foncée", "vif", "vive", "pâle", "couleur",
        ],
        "examples": [
            "C'est une voiture rouge.",
            "Elle porte une robe noire.",
            "Ma couleur préférée, c'est le bleu.",
            "Le ciel est gris.",
            "Il a les cheveux marron.",
            "Une chemise blanche et un pantalon bleu.",
            "Le feu est vert.",
            "Vous aimez le rose ?",
            "Je veux acheter un sac jaune.",
            "Je préfère les couleurs claires aux couleurs foncées.",
        ],
    },
    "vocab_profession": {
        "title": "Profession (직업)",
        "words": [
            "médecin", "dentiste", "infirmier", "infirmière", "avocat", "avocate",
            "professeur", "comptable", "consultant", "consultante",
            "secrétaire", "ingénieur", "designer",
            "plombier", "électricien", "électricienne", "cuisinier", "cuisinière",
            "commerçant", "commerçante", "vendeur", "vendeuse", "serveur", "serveuse",
        ],
        "examples": [
            "Elle est professeur.",
            "Je travaille comme ingénieur.",
            "Je voudrais devenir médecin.",
            "Il est avocat.",
            "Ma mère est comptable.",
            "Qu'est-ce que vous faites dans la vie ?",
            "Elle est consultante.",
            "Ce cuisinier est célèbre.",
            "Mon frère est plombier.",
            "La vendeuse de ce magasin est gentille.",
        ],
    },
    "vocab_bureau": {
        "title": "Le bureau (사무실)",
        "words": [
            "ordinateur", "ordinateur portable", "moniteur", "souris", "clavier", "imprimante",
            "email", "internet", "mot de passe", "fax", "téléphone",
            "bureau", "chaise tournante", "tiroir", "carte de visite", "document", "dossier",
            "réunion", "pause", "tâche", "rapport",
        ],
        "examples": [
            "J'allume l'ordinateur.",
            "J'ai oublié mon mot de passe.",
            "La réunion est à dix heures.",
            "Donnez-moi votre carte de visite.",
            "J'ai envoyé un email.",
            "La souris ne marche pas.",
            "J'ai apporté mon ordinateur portable.",
            "L'internet est lent.",
            "J'ai mis le document dans le tiroir.",
            "Je rédige un rapport.",
        ],
    },
    "vocab_vetements": {
        "title": "Les Vêtements (의복)",
        "words": [
            "chemise", "tee-shirt", "pull", "veste", "manteau", "blouson",
            "pantalon", "jean", "jupe", "short",
            "robe", "costume", "maillot de bain", "pyjama",
            "chaussures", "chaussettes", "baskets", "bottes", "sandales",
            "chapeau", "écharpe", "gants", "ceinture", "sac", "lunettes",
        ],
        "examples": [
            "Je porte un jean.",
            "Elle porte une robe rouge.",
            "Cette chemise est trop grande.",
            "Le chapeau est joli.",
            "Où sont mes chaussures ?",
            "Il fait froid, je mets mon manteau.",
            "J'ai perdu mon sac.",
            "Quelle est votre taille ?",
            "Je peux essayer ?",
            "Je veux acheter une paire de chaussettes.",
        ],
    },
    "vocab_nourriture": {
        "title": "La nourriture (음식)",
        "words": [
            "pain", "riz", "pâtes", "céréales",
            "bœuf", "porc", "poulet", "agneau", "jambon",
            "poisson", "saumon", "thon", "crevettes", "fruits de mer",
            "tomate", "carotte", "oignon", "pomme de terre", "salade", "légumes",
            "pomme", "orange", "banane", "fraise", "raisin", "fruits",
            "lait", "fromage", "beurre", "yaourt", "crème", "œuf",
            "eau", "café", "thé", "jus", "vin", "bière",
            "gâteau", "glace", "chocolat", "bonbon", "biscuit",
            "sel", "poivre", "sucre", "huile", "vinaigre", "sauce",
        ],
        "examples": [
            "Je voudrais du pain, s'il vous plaît.",
            "Je ne mange pas de porc.",
            "Je suis allergique aux fruits de mer.",
            "Je voudrais une salade, s'il vous plaît.",
            "Les fraises sont délicieuses !",
            "Avec ou sans fromage ?",
            "Un café, s'il vous plaît.",
            "Je voudrais une glace au chocolat.",
            "C'est trop salé.",
            "Encore un verre de vin, s'il vous plaît.",
        ],
    },
    "vocab_maison": {
        "title": "La maison (집)",
        "words": [
            "maison", "appartement", "studio", "immeuble", "logement", "étage",
            "pièce", "chambre", "cuisine", "salon", "salle de bains", "toilettes",
            "entrée", "couloir", "balcon", "jardin", "garage",
            "canapé", "fauteuil", "table basse", "télévision", "étagère", "tapis",
            "lit", "oreiller", "couverture", "drap", "armoire", "commode", "réveil",
            "réfrigérateur", "four", "micro-ondes", "cuisinière",
            "casserole", "poêle", "assiette", "verre", "tasse",
            "douche", "baignoire", "lavabo", "miroir", "serviette", "savon",
            "machine à laver", "aspirateur", "climatiseur", "lampe",
            "loyer", "propriétaire", "locataire",
        ],
        "examples": [
            "J'habite dans un appartement au troisième étage.",
            "C'est une grande maison avec un jardin.",
            "L'appartement a trois pièces.",
            "La cuisine est à côté du salon.",
            "Le lit est très confortable.",
            "Le lait est dans le réfrigérateur.",
            "Il n'y a plus de savon.",
            "La machine à laver est en panne.",
            "Le loyer est de 800 euros par mois.",
            "Nous déménageons le mois prochain.",
        ],
    },
    "vocab_transports": {
        "title": "Les transports (교통)",
        "words": [
            "voiture", "bus", "métro", "train", "tramway", "taxi",
            "vélo", "moto", "avion", "bateau",
            "gare", "station", "arrêt", "aéroport", "port", "quai",
            "billet", "ticket", "abonnement", "pass", "correspondance", "ligne", "trajet",
            "permis de conduire", "volant", "essence", "gasoil",
            "station-service", "parking", "feu", "rond-point",
            "à gauche", "à droite", "tout droit",
            "aller", "venir", "prendre", "monter", "descendre", "conduire", "marcher",
        ],
        "examples": [
            "Je prends le métro tous les jours.",
            "Tu viens en voiture ou en bus ?",
            "La gare est loin d'ici ?",
            "Le train part du quai numéro 3.",
            "Un billet aller-retour pour Lyon, s'il vous plaît.",
            "Il faut prendre la correspondance à Châtelet.",
            "Tournez à gauche au prochain feu.",
            "Il n'y a plus d'essence.",
            "Je descends à la prochaine station.",
            "On y va à pied ou en bus ?",
        ],
    },
    "vocab_meteo": {
        "title": "La météo (날씨)",
        "words": [
            "Il fait beau", "Il fait mauvais", "Il fait chaud", "Il fait froid",
            "Il fait frais", "Il fait doux",
            "Il y a du soleil", "Il y a du vent", "Il y a des nuages",
            "Il y a du brouillard", "Il pleut", "Il neige", "Il gèle",
            "soleil", "pluie", "neige", "vent", "nuage", "brouillard", "orage",
            "tempête", "arc-en-ciel", "chaleur", "froid", "température", "météo", "degré",
            "printemps", "été", "automne", "hiver",
        ],
        "examples": [
            "Quel temps fait-il aujourd'hui ?",
            "Il fait beau et chaud !",
            "Tu as vu la météo ?",
            "Il paraît qu'il va pleuvoir demain.",
            "Il fait combien de degrés ?",
            "Il fait 25 degrés.",
            "Il fait doux au printemps.",
            "Il neige en décembre.",
            "Il y a du brouillard ce matin.",
            "J'ai vu un arc-en-ciel !",
        ],
    },
    "vocab_emotions": {
        "title": "Les émotions (감정)",
        "words": [
            "heureux", "heureuse", "content", "contente", "joyeux", "joyeuse",
            "enthousiaste", "calme", "fier", "fière", "soulagé", "soulagée",
            "amoureux", "amoureuse", "reconnaissant", "reconnaissante",
            "triste", "fatigué", "fatiguée", "stressé", "stressée",
            "inquiet", "inquiète", "en colère", "déçu", "déçue",
            "jaloux", "jalouse", "embarrassé", "embarrassée",
            "ennuyé", "ennuyée", "effrayé", "effrayée", "déprimé", "déprimée", "énervé", "énervée",
            "avoir peur", "avoir honte", "avoir envie", "avoir l'air", "avoir du mal à",
        ],
        "examples": [
            "Je suis très heureux !",
            "Je suis content de te voir.",
            "Pourquoi tu es si triste ?",
            "Je suis fatiguée ce soir.",
            "Je suis très stressé en ce moment.",
            "Je suis déçu du résultat.",
            "J'ai peur des araignées.",
            "Tu as l'air fatigué.",
            "J'ai du mal à dormir.",
            "Je suis fier de toi !",
        ],
    },
    "vocab_voyage": {
        "title": "Le voyage (여행)",
        "words": [
            "aéroport", "vol", "billet d'avion", "passeport", "valise",
            "bagage à main", "enregistrement", "carte d'embarquement",
            "douane", "arrivée", "départ", "escale", "retard",
            "chambre", "réservation", "réception", "petit déjeuner",
            "clé", "carte", "ascenseur",
            "train", "métro", "bus", "taxi", "aller simple", "aller-retour",
            "quai", "correspondance", "arrêt",
            "voyage", "touriste", "guide", "monument", "musée", "plage", "montagne",
        ],
        "examples": [
            "Où est la station de métro la plus proche ?",
            "Vous avez une chambre pour deux personnes ?",
            "Je voudrais un billet pour Paris, s'il vous plaît.",
            "Le vol est à l'heure ?",
            "C'est combien pour une nuit ?",
            "Pouvez-vous recommander un bon restaurant ?",
            "Je suis perdu. Pouvez-vous m'aider ?",
            "J'ai perdu mon passeport.",
            "Le vol est en retard.",
            "Pouvez-vous répéter ?",
        ],
    },
    "vocab_ecole": {
        "title": "L'école (학교)",
        "words": [
            "école", "collège", "lycée", "université", "fac",
            "salle de classe", "cantine", "couloir", "récréation", "cours",
            "professeur", "élève", "étudiant", "étudiante", "directeur", "directrice",
            "cahier", "livre", "stylo", "crayon", "règle", "gomme",
            "sac à dos", "cartable", "tableau", "bureau",
            "mathématiques", "français", "anglais", "histoire", "géographie",
            "sciences", "éducation physique", "musique", "philosophie",
            "étudier", "apprendre", "réviser", "passer un examen",
            "réussir", "échouer", "rendre un devoir", "prendre des notes",
        ],
        "examples": [
            "J'étudie le français.",
            "J'ai un examen demain.",
            "Je révise avant l'examen.",
            "J'ai réussi mon bac !",
            "Je prends des notes en cours.",
            "Lève la main si tu as une question.",
            "Il a séché le cours de maths.",
            "Je suis fort en maths.",
            "Je dois rendre mon devoir.",
            "J'étudie à la bibliothèque.",
        ],
    },
    "vocab_animaux": {
        "title": "Les animaux (동물)",
        "words": [
            "chien", "chienne", "chat", "chatte", "lapin", "hamster",
            "poisson rouge", "oiseau",
            "cheval", "vache", "bœuf", "cochon", "mouton", "chèvre",
            "poule", "coq", "canard",
            "lion", "tigre", "éléphant", "girafe", "ours", "loup", "renard",
            "singe", "serpent", "grenouille", "dauphin", "pingouin",
            "abeille", "moustique", "fourmi", "araignée", "escargot", "papillon",
        ],
        "examples": [
            "Tu as un animal de compagnie ?",
            "Oui, j'ai un chien. Il s'appelle Rex.",
            "J'adore les chats mais j'ai peur des chiens.",
            "Ma fille veut un lapin.",
            "J'ai peur des araignées.",
            "J'ai vu un lion au zoo.",
            "Je promène mon chien.",
            "L'oiseau chante.",
            "Il y a beaucoup de moustiques.",
            "Il y a un papillon dans le jardin.",
        ],
    },
    "vocab_ville": {
        "title": "La ville et les lieux (도시·장소)",
        "words": [
            "boulangerie", "pharmacie", "banque", "poste", "librairie",
            "supermarché", "marché", "boucherie",
            "bibliothèque", "cinéma", "musée", "théâtre", "parc",
            "stade", "piscine", "restaurant", "café",
            "église", "place", "aéroport", "hôtel", "gare", "hôpital", "école", "mairie",
            "à droite", "à gauche", "en face de", "près de", "loin de",
            "entre", "au coin de", "devant", "derrière",
        ],
        "examples": [
            "Excusez-moi, où est la pharmacie la plus proche ?",
            "Pour aller à la gare, s'il vous plaît ?",
            "C'est loin d'ici ?",
            "Prenez la première rue à gauche.",
            "Continuez tout droit jusqu'au feu rouge.",
            "C'est à cinq minutes à pied.",
            "Le café est à droite de la gare.",
            "Le musée est entre le parc et l'église.",
            "Il y a une boulangerie près d'ici ?",
            "J'emprunte des livres à la bibliothèque.",
        ],
    },
    "vocab_achats": {
        "title": "Les achats et l'argent (쇼핑·돈)",
        "words": [
            "boulangerie", "boucherie", "poissonnerie", "fromagerie",
            "pharmacie", "fleuriste", "librairie", "grand magasin", "supermarché",
            "réduction", "caisse", "remboursement", "taille",
            "panier", "chariot", "espèces", "ticket de caisse", "monnaie", "carte",
            "coûter", "valoir", "payer", "dépenser", "économiser",
            "rembourser", "acheter", "vendre", "chercher", "essayer",
        ],
        "examples": [
            "Je peux vous aider ?",
            "Je cherche une veste en cuir.",
            "Vous faites quelle taille ?",
            "Est-ce que je peux l'essayer ?",
            "C'est combien, s'il vous plaît ?",
            "Par carte, s'il vous plaît.",
            "C'est trop cher.",
            "Je voudrais rembourser cet article.",
            "Vous avez le ticket de caisse ?",
            "C'est une bonne affaire !",
        ],
    },
    "vocab_loisirs": {
        "title": "Les loisirs et les sports (여가·스포츠)",
        "words": [
            "football", "basket", "tennis", "volley", "natation", "course à pied",
            "vélo", "randonnée", "ski", "yoga", "boxe", "gymnastique", "golf", "rugby",
            "regarder des films", "dessiner", "peindre", "voyager", "danser",
            "lire", "écouter de la musique", "jouer aux jeux vidéo", "se promener", "cuisiner",
            "piano", "guitare", "violon", "violoncelle", "saxophone",
            "trompette", "flûte", "batterie",
            "tous les jours", "souvent", "rarement", "jamais", "parfois",
        ],
        "examples": [
            "Tu fais du sport ?",
            "Je fais du jogging trois fois par semaine.",
            "Tu as des loisirs ?",
            "J'aime lire et écouter de la musique.",
            "Tu joues d'un instrument ?",
            "Oui, je joue de la guitare depuis cinq ans.",
            "Je joue au football avec mes amis.",
            "Je fais de la natation tous les samedis.",
            "J'aime faire du vélo.",
            "Je fais de la randonnée le week-end.",
        ],
    },
    "vocab_caractere": {
        "title": "Le caractère et la personnalité (성격)",
        "words": [
            "sympathique", "sympa", "gentil", "gentille",
            "courageux", "courageuse", "honnête", "créatif", "créative",
            "sociable", "travailleur", "travailleuse",
            "généreux", "généreuse", "drôle",
            "paresseux", "paresseuse", "bavard", "bavarde", "têtu", "têtue",
            "susceptible", "avare", "impatient", "impatiente", "égoïste",
            "réservé", "réservée", "timide", "indépendant", "indépendante",
            "ambitieux", "ambitieuse", "perfectionniste", "sensible", "sérieux", "sérieuse",
        ],
        "examples": [
            "Comment tu es dans la vie ?",
            "Je suis plutôt réservé mais honnête.",
            "Il est vraiment sympa.",
            "Elle est très travailleuse.",
            "Tu as des défauts ?",
            "Je suis un peu perfectionniste et impatient.",
            "Il est têtu comme une mule.",
            "C'est quelqu'un de très gentil.",
            "Elle est créative et ambitieuse.",
            "Il a un caractère difficile.",
        ],
    },
    "vocab_sante": {
        "title": "La santé (건강)",
        "words": [
            "avoir mal à la tête", "avoir mal au ventre", "avoir mal à la gorge",
            "avoir mal au dos", "avoir de la fièvre", "avoir le nez qui coule",
            "tousser", "éternuer", "se sentir fatigué",
            "avoir des vertiges", "vomir",
            "grippe", "allergie", "fracture", "hypertension", "rhume", "migraine",
            "médecin", "docteur", "infirmier", "infirmière",
            "ordonnance", "médicament", "comprimé", "sirop", "pommade",
            "consultation", "rendez-vous", "salle d'attente", "assurance maladie",
        ],
        "examples": [
            "Qu'est-ce qui ne va pas ?",
            "J'ai mal à la gorge et de la fièvre depuis deux jours.",
            "Je me sens vraiment mal.",
            "Je voudrais prendre rendez-vous avec le docteur Martin.",
            "Le plus tôt possible, s'il vous plaît.",
            "Vous avez quelque chose contre la toux ?",
            "Prenez ce sirop, trois fois par jour.",
            "J'ai le nez qui coule.",
            "J'ai des vertiges quand je me lève.",
            "Je dois prendre un médicament.",
        ],
    },
    "vocab_nombres": {
        "title": "Les nombres (숫자)",
        "words": [
            "zéro", "un", "une", "deux", "trois", "quatre", "cinq",
            "six", "sept", "huit", "neuf", "dix",
            "onze", "douze", "treize", "quatorze", "quinze",
            "seize", "dix-sept", "dix-huit", "dix-neuf", "vingt",
            "trente", "quarante", "cinquante", "soixante",
            "soixante-dix", "quatre-vingts", "quatre-vingt-dix",
            "cent", "mille", "un million",
            "premier", "première", "deuxième", "troisième",
            "quatrième", "cinquième", "dixième", "dernier", "dernière",
        ],
        "examples": [
            "J'ai vingt-cinq ans.",
            "Ça fait combien ?",
            "C'est dix euros.",
            "Nous sommes le premier mai.",
            "Il habite au troisième étage.",
            "Pour la deuxième fois.",
            "Il y a trente élèves.",
            "Cent euros, s'il vous plaît.",
            "À droite à la première rue.",
            "Mille étoiles.",
        ],
    },
    "vocab_heure": {
        "title": "L'heure et le temps (시간)",
        "words": [
            "Quelle heure est-il", "Il est une heure", "Il est deux heures",
            "Il est midi", "Il est minuit", "À quelle heure",
            "et quart", "et demie", "moins le quart",
            "du matin", "de l'après-midi", "du soir",
            "aube", "matin", "matinée", "midi", "après-midi",
            "soir", "soirée", "nuit", "minuit",
            "pendant", "depuis", "dans", "il y a",
            "tous les jours", "toutes les semaines",
            "une fois par jour", "deux fois par semaine", "toujours", "maintenant",
        ],
        "examples": [
            "Quelle heure est-il ?",
            "Il est trois heures et quart.",
            "Il est six heures et demie.",
            "Il est sept heures moins le quart.",
            "Le train part à dix-huit heures trente.",
            "Le film commence dans vingt minutes.",
            "J'apprends le français depuis six mois.",
            "Je t'ai attendu pendant une heure.",
            "Il y a deux jours, il neigeait.",
            "Je fais du sport tous les matins.",
        ],
    },
    "vocab_nature": {
        "title": "La nature (자연)",
        "words": [
            "montagne", "colline", "forêt", "bois", "plaine", "désert",
            "plage", "côte", "falaise", "île", "vallée", "prairie", "volcan",
            "rivière", "fleuve", "lac", "océan", "mer", "cascade",
            "arbre", "fleur", "herbe", "feuille", "branche", "racine",
            "champignon", "rose", "chêne", "sapin",
            "soleil", "lune", "étoiles", "ciel", "foudre", "tonnerre",
            "tempête", "arc-en-ciel", "sécheresse", "inondation",
        ],
        "examples": [
            "La vue est magnifique.",
            "Il y a une forêt derrière la maison.",
            "Le fleuve traverse la ville.",
            "Les montagnes sont couvertes de neige.",
            "Le soleil se couche sur la mer.",
            "Les roses fleurissent dans le jardin.",
            "Les feuilles tombent en automne.",
            "Je me suis promené près du lac.",
            "Le tonnerre me fait peur.",
            "Le sable est doux sur la plage.",
        ],
    },
    "vocab_pays": {
        "title": "Les pays et les nationalités (나라·국적)",
        "words": [
            "Corée du Sud", "France", "Japon", "Chine",
            "États-Unis", "Royaume-Uni", "Allemagne", "Italie",
            "Espagne", "Portugal", "Brésil", "Russie", "Canada", "Belgique", "Suisse",
            "coréen", "coréenne", "français", "française",
            "japonais", "japonaise", "chinois", "chinoise",
            "américain", "américaine", "britannique",
            "allemand", "allemande", "italien", "italienne",
            "espagnol", "espagnole", "belge", "suisse", "russe",
            "Europe", "Asie", "Afrique", "Amérique du Nord", "Amérique du Sud", "Océanie",
        ],
        "examples": [
            "Je suis coréen.",
            "D'où viens-tu ?",
            "Je viens de Corée.",
            "Il est de nationalité française.",
            "Quelle est ta nationalité ?",
            "Je suis né en Corée mais je vis en France.",
            "Je suis allé au Japon.",
            "J'habite aux États-Unis.",
            "Elle est italienne.",
            "De quel pays venez-vous ?",
        ],
    },
    "vocab_technologie": {
        "title": "La technologie et les médias (기술·미디어)",
        "words": [
            "téléphone portable", "smartphone", "ordinateur", "ordinateur portable",
            "tablette", "écran", "clavier", "souris", "imprimante",
            "écouteurs", "enceintes", "caméra", "batterie", "chargeur",
            "Internet", "réseau", "Wi-Fi", "site web", "application",
            "mot de passe", "compte", "profil", "réseaux sociaux",
            "messagerie", "e-mail", "vidéoconférence", "notification",
            "télécharger", "envoyer", "partager", "publier",
            "s'abonner", "se connecter", "se déconnecter", "cliquer", "faire défiler",
            "télévision", "radio", "journal", "magazine",
            "podcast", "série", "documentaire", "publicité", "chaîne",
        ],
        "examples": [
            "Mon téléphone est déchargé.",
            "Tu peux me donner le mot de passe Wi-Fi ?",
            "J'ai partagé la vidéo sur les réseaux sociaux.",
            "Je me suis abonné à sa chaîne.",
            "L'écran est bloqué.",
            "J'ai envoyé un e-mail.",
            "Je peux emprunter ton chargeur ?",
            "Je reçois trop de notifications.",
            "J'ai téléchargé la vidéo.",
            "Je suis en vidéoconférence.",
        ],
    },
    "vocab_cuisine": {
        "title": "La cuisine et les recettes (요리)",
        "words": [
            "couper", "éplucher", "émincer", "hacher", "râper", "mélanger",
            "remuer", "verser", "ajouter", "assaisonner",
            "faire bouillir", "faire cuire", "faire frire", "rôtir",
            "griller", "mijoter", "cuire à la vapeur", "réchauffer",
            "couteau", "casserole", "poêle", "four", "micro-ondes", "réfrigérateur",
            "planche à découper", "bol", "passoire", "fouet", "spatule", "tablier",
            "farine", "sucre", "sel", "poivre", "huile d'olive", "beurre",
            "œufs", "lait", "crème", "ail", "oignon", "herbes",
        ],
        "examples": [
            "D'abord, épluchez les carottes.",
            "Ensuite, faites-les cuire à la vapeur pendant 10 minutes.",
            "Ajoutez du sel et du poivre selon votre goût.",
            "Laissez mijoter 20 minutes à feu doux.",
            "J'émince les oignons.",
            "Versez le lait.",
            "Mélangez bien.",
            "Préchauffez le four à 180 degrés.",
            "Hachez l'ail.",
            "Réchauffez le plat.",
        ],
    },
    "vocab_verbes": {
        "title": "Les verbes essentiels (핵심 동사)",
        "words": [
            "être", "avoir", "faire",
            "aller", "venir", "partir", "arriver", "rentrer", "monter", "descendre",
            "pouvoir", "vouloir", "devoir", "savoir", "connaître",
            "parler", "écouter", "regarder", "lire", "écrire",
            "manger", "boire", "dormir", "travailler", "habiter",
            "aimer", "préférer", "acheter", "vendre", "donner",
            "prendre", "mettre", "voir", "penser", "croire",
        ],
        "examples": [
            "Je suis étudiant.",
            "J'ai vingt ans.",
            "Je fais du sport.",
            "Je viens de Corée.",
            "Pouvez-vous m'aider ?",
            "Je voudrais un café.",
            "Je dois partir.",
            "Je sais nager.",
            "Je connais Paris.",
            "J'écoute de la musique.",
        ],
    },
    "vocab_adjectifs": {
        "title": "Les adjectifs courants (자주 쓰는 형용사)",
        "words": [
            "grand", "grande", "petit", "petite", "long", "longue", "court", "courte",
            "haut", "haute", "bas", "basse", "gros", "grosse", "mince",
            "beau", "belle", "laid", "laide", "bon", "bonne", "mauvais", "mauvaise",
            "chaud", "chaude", "froid", "froide", "rapide", "lent", "lente",
            "fort", "forte", "faible", "propre", "sale",
            "sympa", "gentil", "gentille", "timide", "courageux", "courageuse",
            "drôle", "sérieux", "sérieuse", "paresseux", "paresseuse",
            "intelligent", "intelligente", "créatif", "créative", "calme",
            "magnifique", "formidable", "délicieux", "délicieuse",
            "terrible", "bizarre", "intéressant", "intéressante",
            "ennuyeux", "ennuyeuse", "difficile", "facile",
            "possible", "impossible", "nécessaire",
        ],
        "examples": [
            "Elle est grande.",
            "Le repas est vraiment délicieux.",
            "Ce film est intéressant.",
            "Ma chambre est propre.",
            "Il est très gentil.",
            "L'examen était difficile.",
            "Quel paysage magnifique !",
            "Une décision rapide est nécessaire.",
            "Un verre d'eau froide, s'il vous plaît.",
            "C'est impossible.",
        ],
    },
    "vocab_travail": {
        "title": "Le travail et l'entreprise (직장·회사)",
        "words": [
            "patron", "patronne", "directeur", "directrice", "manager",
            "collègue", "employé", "employée", "chef de projet",
            "stagiaire", "freelance", "client", "cliente", "fournisseur",
            "bureau", "réunion", "projet", "tâche", "délai", "rapport",
            "présentation", "objectif", "budget", "contrat", "pause",
            "télétravail", "promotion", "salaire", "augmentation", "heures supplémentaires",
            "CV", "lettre de motivation", "entretien d'embauche", "offre d'emploi",
            "poser sa candidature", "être embauché", "démissionner",
            "être licencié", "prendre sa retraite",
        ],
        "examples": [
            "Je suis en réunion.",
            "On a une deadline demain.",
            "Je dois finir ce rapport.",
            "Tu peux m'envoyer le fichier ?",
            "Il est en déplacement.",
            "Je prends congé la semaine prochaine.",
            "Il y a une réunion à 9h.",
            "Je fais du télétravail.",
            "J'ai un entretien d'embauche.",
            "Je voudrais demander une augmentation.",
        ],
    },
    "vocab_expressions": {
        "title": "Les expressions idiomatiques (관용표현)",
        "words": [
            "avoir la tête dans les nuages", "avoir le cafard",
            "casser les pieds", "ne pas avoir la langue dans sa poche",
            "avoir le coup de main", "garder la tête froide", "se serrer la ceinture",
            "poser un lapin", "donner sa langue au chat", "il pleut des cordes",
            "avoir d'autres chats à fouetter", "quand les poules auront des dents",
            "être doux comme un agneau",
            "casser la croûte", "avoir la pêche", "ce n'est pas la mer à boire",
            "manger sur le pouce", "aller comme sur des roulettes", "mettre les bouchées doubles",
            "En effet", "En tout cas", "À propos", "Bref",
            "De rien", "Avec plaisir", "À vrai dire", "En revanche", "Tant pis", "Tant mieux",
        ],
        "examples": [
            "J'ai le cafard aujourd'hui.",
            "Il m'a posé un lapin !",
            "Tu donnes ta langue au chat ?",
            "Bref, je ne suis pas disponible.",
            "Il pleut des cordes.",
            "Ça va comme sur des roulettes.",
            "De rien.",
            "À vrai dire, je ne suis pas d'accord.",
            "Tant pis !",
            "Tant mieux !",
        ],
    },
}


# ── 스크립트 생성 ─────────────────────────────────────────────────
def generate(stem: str, data: dict) -> str:
    """ElevenLabs TTS 스크립트 생성."""
    lines = [
        f"# Vocabulaire — {data['title']}",
        VOICE_HEADER,
        "",
    ]
    # 단어 부분 (0.5초 간격)
    for word in data["words"]:
        lines.append(f"[FR-Vocab] {word}.")
        lines.append('<break time="0.5s"/>')

    lines.append('<break time="2.0s"/>')
    lines.append("")

    # 예문 부분 (1.0초 간격)
    for ex in data["examples"]:
        lines.append(f"[FR-Vocab] {ex}")
        lines.append('<break time="1.0s"/>')

    return "\n".join(lines)


def main():
    print(f"📝 Vocabulaire TTS 스크립트 {len(VOCAB)}개 생성 중...\n")
    for stem, data in VOCAB.items():
        path = SCRIPTS_DIR / f"{stem}.txt"
        path.write_text(generate(stem, data), encoding="utf-8")
        print(f"  ✓ {path}  ({len(data['words'])}단어 + {len(data['examples'])}예문)")

    print(f"\n✨ 완료. {len(VOCAB)}개 스크립트가 {SCRIPTS_DIR}/ 에 생성됨.\n")
    print("다음 단계 (mac 터미널):")
    print("  cd ~/Documents/Claude/Projects/French\\ Books/My\\ first\\ French\\ 3.0/firstfrench-audio")
    print("  for f in scripts/vocab_*.txt; do")
    print('      stem=$(basename "$f" .txt)')
    print('      python3 generate_audio.py "$stem"')
    print("  done")
    print("  git add audio/vocab_*.mp3 scripts/vocab_*.txt")
    print("  git commit -m 'feat: add vocabulaire TTS for 30 pages'")
    print("  git push")


if __name__ == "__main__":
    main()
