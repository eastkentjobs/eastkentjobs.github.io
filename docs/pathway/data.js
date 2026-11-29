// Pathway data. Plain JavaScript so the page works from any phone with no server.
// SKILLS: transferable skills, the words that show them in a CV, and how to get them if missing.
window.PATHWAY = {};

PATHWAY.SKILLS = {
  customer:  { name: "Customer service", words: ["customer service", "customers", "customer", "front of house", "reception", "receptionist", "guest", "complaints", "client"], get: "Any shop, café or reception job builds this fast. Volunteering in a charity shop counts too." },
  team:      { name: "Teamwork", words: ["team player", "teamwork", "team member", "part of a team", "as a team", "colleagues", "worked with others"], get: "Every job and volunteering role builds this. Say how you helped the team on your CV." },
  manual:    { name: "Physical / manual work", words: ["manual handling", "lifting", "physical", "labour", "labourer", "loading", "unloading", "on my feet", "heavy"], get: "Warehouse, labouring and retail stock jobs. A Manual Handling course (often half a day) helps." },
  stock:     { name: "Stock, picking and packing", words: ["stock", "replenishment", "inventory", "picking", "packing", "picker", "packer", "merchandising", "deliveries", "goods in", "stock rotation"], get: "Retail night-fill, warehouse and Christmas temp jobs teach this in days." },
  cash:      { name: "Cash and tills", words: ["cash handling", "till", "tills", "cashier", "checkout", "cashing up", "payments"], get: "Shop and hospitality jobs. Employers train you on the till." },
  driving:   { name: "Driving licence", words: ["full uk driving licence", "driving licence", "full licence", "clean licence", "van driver", "delivery driver", "multi-drop", "driver"], get: "Ask your work coach about help with driving lessons or test costs." },
  safety:    { name: "Health and safety", words: ["health and safety", "health & safety", "risk assessment", "coshh", "ppe", "first aid", "fire marshal", "safe working"], get: "Short courses: Level 1/2 Health & Safety, First Aid at Work. Often free through your work coach." },
  food:      { name: "Food and kitchen", words: ["food hygiene", "food safety", "kitchen", "chef", "cook", "catering", "barista", "kitchen porter", "food preparation"], get: "Level 2 Food Hygiene (online, a few hours). Kitchen porter jobs need no experience." },
  care:      { name: "Caring for people", words: ["carer", "caring", "care assistant", "care worker", "care home", "social care", "health care", "domiciliary", "support worker", "personal care", "elderly", "dementia", "disabilities", "disability", "healthcare", "patients", "safeguarding", "care certificate", "looked after"], get: "Care jobs train you from scratch with the Care Certificate. Volunteering or caring for family counts." },
  children:  { name: "Working with children", words: ["childcare", "children", "nursery", "babysitting", "teaching assistant", "youth club", "youth worker", "early years", "nanny"], get: "Volunteer at a school, club or nursery. A Level 2 Early Years course is a common first step." },
  admin:     { name: "Admin and office", words: ["admin", "administration", "administrative", "data entry", "filing", "office", "scheduling", "diary", "paperwork", "minutes", "invoices"], get: "Free Essential Digital Skills courses at Kent Adult Education. Volunteering in an office counts." },
  computer:  { name: "Computer skills", words: ["microsoft office", "microsoft word", "ms word", "excel", "outlook", "computer", "it skills", "typing", "spreadsheets", "email", "google docs", "teams"], get: "Free Essential Digital Skills courses (Kent Adult Education, local libraries)." },
  it:        { name: "IT and tech", words: ["it support", "technical support", "helpdesk", "help desk", "coding", "programming", "software", "networking", "hardware", "website", "python", "javascript", "cyber"], get: "Free online courses (e.g. Google IT Support), Skills Bootcamps in digital skills." },
  trades:    { name: "Tools and practical trades", words: ["tools", "diy", "maintenance", "repairs", "painting", "decorating", "joinery", "carpentry", "plumbing", "electrical", "bricklaying", "plastering", "tiling", "handyman", "groundworks", "building"], get: "Skills Bootcamps in construction, college evening courses, or labouring alongside a trade." },
  machines:  { name: "Machines and production", words: ["forklift", "flt", "counterbalance", "reach truck", "machine operator", "production line", "production", "assembly", "machinery", "manufacturing", "packaging line"], get: "Production operative jobs train on the job. A forklift course takes 3–5 days." },
  cleaning:  { name: "Cleaning and housekeeping", words: ["cleaning", "cleaner", "housekeeping", "housekeeper", "domestic", "janitor", "caretaker", "hygiene standards"], get: "Cleaning jobs need no experience and are easy to start part-time." },
  security:  { name: "Security and stewarding", words: ["security", "sia", "door supervisor", "steward", "stewarding", "cctv", "patrol", "loss prevention"], get: "An SIA licence course (usually around a week). Ask your work coach about funded places." },
  phone:     { name: "Phone and talking to people", words: ["telephone", "phone", "call centre", "contact centre", "calls", "communication skills", "communicating", "listening"], get: "Call centre and reception jobs. Good communication is the main thing they look for." },
  sales:     { name: "Sales", words: ["sales", "selling", "targets", "upselling", "commission", "kpi", "kpis", "retail sales", "leads"], get: "Retail and hospitality jobs with targets build this quickly." },
  reliable:  { name: "Reliable, shifts and nights", words: ["shift", "shifts", "nights", "night shift", "weekends", "punctual", "reliable", "flexible", "early starts", "attendance"], get: "Show a good attendance record anywhere: a job, a course or volunteering." },
  lead:      { name: "Leading and training others", words: ["supervisor", "team leader", "manager", "managed", "supervised", "trained new", "training new", "shift leader", "key holder", "keyholder", "mentor"], get: "Ask to train new starters or become a key holder in your current or next job." },
  numbers:   { name: "Numbers and money", words: ["maths", "numeracy", "budget", "budgeting", "accounts", "bookkeeping", "payroll", "finance", "calculations", "stock counts", "cash up"], get: "Free English and maths courses (Functional Skills) at Kent Adult Education and colleges." },
  creative:  { name: "Creative and digital media", words: ["design", "photoshop", "canva", "social media", "photography", "video", "art", "graphic", "content", "marketing", "illustrator"], get: "Build a small portfolio. Free courses and Skills Bootcamps in creative and digital skills." },
  outdoors:  { name: "Outdoors, animals and land", words: ["animals", "animal", "dog", "dogs", "farm", "farming", "horses", "gardening", "gardener", "landscaping", "grounds", "kennel", "agriculture", "harvest"], get: "Seasonal farm work, volunteering at an animal rescue, or a land-based course." },
  fitness:   { name: "Sport and fitness", words: ["gym", "fitness", "sports", "sport", "coaching", "coach", "personal trainer", "lifeguard", "football", "swimming"], get: "Coaching badges, a Level 2 Gym Instructor course or a lifeguard (NPLQ) course." },
  forces:    { name: "Armed Forces experience", words: ["army", "royal navy", "raf", "royal air force", "military", "royal marines", "veteran", "british army", "armed forces", "reservist"], get: "Forces experience transfers well. Ask about the Armed Forces Champion at your Jobcentre." },
  english:   { name: "Writing and English", words: ["gcse english", "gcse english", "writing reports", "report writing", "letters", "proofreading", "written communication"], get: "Free Functional Skills English courses at Kent Adult Education and colleges." },
  volunteer: { name: "Volunteering", words: ["volunteer", "volunteering", "voluntary", "charity", "community"], get: "Volunteering is a great way in to almost any sector. Ask your work coach about local roles." },
};

// Job types for people without a CV (tick-box mode). Each gives the skills that job usually builds.
PATHWAY.JOBS = [
  ["Shop / retail", ["customer", "team", "cash", "stock", "reliable", "sales"]],
  ["Café, bar or restaurant", ["customer", "team", "food", "cash", "reliable"]],
  ["Kitchen / chef", ["food", "team", "safety", "reliable", "manual"]],
  ["Warehouse, picking or packing", ["stock", "manual", "team", "safety", "reliable"]],
  ["Delivery or driving", ["driving", "customer", "reliable", "manual"]],
  ["Labouring or building", ["manual", "trades", "safety", "team"]],
  ["Factory or production line", ["machines", "manual", "safety", "team", "reliable"]],
  ["Cleaning or housekeeping", ["cleaning", "reliable", "safety"]],
  ["Care work (or caring for family)", ["care", "customer", "reliable", "safety"]],
  ["Childcare or school", ["children", "care", "team", "english"]],
  ["Office or admin", ["admin", "computer", "phone", "numbers", "english"]],
  ["Call centre or reception", ["phone", "customer", "computer", "admin"]],
  ["Security or stewarding", ["security", "customer", "reliable", "safety"]],
  ["Sales", ["sales", "customer", "phone", "numbers"]],
  ["Hotel or cleaning rooms", ["cleaning", "customer", "team", "reliable"]],
  ["Farm, garden or animals", ["outdoors", "manual", "reliable"]],
  ["Gym, sport or coaching", ["fitness", "customer", "lead"]],
  ["IT or computers", ["it", "computer", "admin"]],
  ["Design, media or social media", ["creative", "computer"]],
  ["Armed Forces", ["forces", "team", "lead", "safety", "reliable"]],
  ["Supervisor or team leader (any job)", ["lead", "team", "reliable"]],
  ["Volunteering (any)", ["volunteer", "team", "customer"]],
];

// SECTORS. skills = what the sector values (2 = really important, 1 = helps).
// jobwords = words in job titles on our live board, to show local jobs and pay.
// Sectors with "full" have a researched page; the rest are coming next.
PATHWAY.SECTORS = [
  {
    id: "admin", name: "Admin", icon: "🗂️", full: true,
    skills: { admin: 2, computer: 2, phone: 1, english: 1, numbers: 1, customer: 1 },
    jobwords: ["admin", "administrator", "receptionist", "clerk", "data entry", "commercial support", "office assistant", "business support", "administration", "administrative", "secretary", "pa ", "office manager", "office support", "office coordinator", "office administrator", "office junior", "back office", "front office", "clerical"],
    about: "Keeping offices running: answering phones and emails, booking appointments, updating records and greeting visitors. Admin jobs are in almost every organisation – GP surgeries, schools, councils, solicitors, builders and charities – so there are steady openings across East Kent. Most are Monday to Friday office hours, with plenty of part-time roles.",
    expect: ["Lots of computer work: email, Word, Excel and booking systems", "Answering the phone and dealing with visitors", "Keeping records accurate and private", "Usually office hours, Monday to Friday"],
    roles: ["Administration assistant", "Receptionist (including GP and dental)", "Data entry clerk", "Office junior", "School office assistant", "Business administration apprentice"],
    needs: {"experience": "Often none for junior roles, but any office, reception or volunteering experience helps a lot.", "quals": "Usually none required. Many employers like GCSE (or Functional Skills) English and maths and basic Microsoft Office skills.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about free computer and English or maths courses, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Brush up your computer skills", "d": "Free Essential Digital Skills courses cover email, Word and online safety. Practise typing and simple spreadsheets."}, {"t": "Get some office experience", "d": "Volunteering on a charity reception or helping with a club's paperwork counts and looks good on a CV."}, {"t": "Apply for junior admin and reception jobs", "d": "Look at admin jobs on our board. Show you are organised, polite on the phone and good with detail."}, {"t": "Grow your career", "d": "A Level 2 or 3 Business Administration apprenticeship or course leads to office manager, PA or specialist roles like HR and payroll."}],
    links: [["National Careers Service – receptionist", "https://nationalcareers.service.gov.uk/job-profiles/receptionist"], ["National Careers Service – Civil Service admin officer", "https://nationalcareers.service.gov.uk/job-profiles/civil-service-administrative-officer"], ["Find an apprenticeship – business administration", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=business%20administration&location=Margate&distance=30"], ["Kent Adult Education – courses", "https://www.kentadulteducation.co.uk/"]],
  },
  {
    id: "marketing", name: "Marketing", icon: "📣", full: true,
    skills: { creative: 2, computer: 2, english: 2, sales: 1 },
    jobwords: ["marketing", "social media", "content", "communications", "comms", "pr "],
    about: "Helping businesses get noticed: social media posts, websites, emails, adverts and events. Smaller businesses in East Kent often want one person who can do a bit of everything, especially social media. It is a competitive area, so a small portfolio of work you have done – even for a club, charity or friend's business – makes a big difference.",
    expect: ["Writing posts, emails and short adverts", "Using tools like Canva, Facebook, Instagram and website builders", "Looking at numbers to see what works", "Mostly office or hybrid working"],
    roles: ["Marketing assistant", "Social media assistant", "Content creator", "Marketing apprentice", "Events assistant", "Sales and marketing administrator"],
    needs: {"experience": "Usually some – a portfolio of posts or designs you have made helps more than qualifications.", "quals": "None required for assistant roles. Good written English is essential. A digital marketing apprenticeship or Skills Bootcamp is a common route in.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about Skills Bootcamps in digital marketing or creative skills, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Build a small portfolio", "d": "Run social media for a local club, charity or small business for free. Screenshot what you made and the results."}, {"t": "Learn the free tools", "d": "Canva, Meta Business Suite and free online marketing courses (such as Google's free digital skills courses) are a good start."}, {"t": "Apply for assistant and apprentice roles", "d": "Show your portfolio with your CV. Retail and hospitality experience counts – you know what customers want."}, {"t": "Grow your career", "d": "Move to marketing executive, then specialise in social media, content or digital advertising."}],
    links: [["National Careers Service – marketing executive", "https://nationalcareers.service.gov.uk/job-profiles/marketing-executive"], ["National Careers Service – social media manager", "https://nationalcareers.service.gov.uk/job-profiles/social-media-manager"], ["Find an apprenticeship – marketing", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=marketing&location=Margate&distance=30"], ["Kent Adult Education – Skills Bootcamps", "https://www.kentadulteducation.co.uk/learning-with-us/skills-bootcamps/"]],
  },
  {
    id: "agriculture", name: "Agriculture", icon: "🚜", full: true,
    skills: { outdoors: 2, manual: 2, reliable: 1, machines: 1, driving: 1 },
    jobwords: ["farm", "harvest", "picker", "grower", "agricultur", "horticultur", "glasshouse", "greenhouse", "packhouse", "nursery operative", "tractor"],
    about: "Growing and harvesting food and plants, and looking after farm animals and land. East Kent is one of the country's main growing areas, with large glasshouses in Thanet, fruit farms and arable land. There is lots of seasonal work picking, packing and planting, and year-round jobs in glasshouses and packhouses. It suits people who like being active and outdoors.",
    expect: ["Outdoor or glasshouse work in all weathers", "Early starts and busy seasons (spring to autumn)", "Repetitive picking, packing and planting", "Machinery and vehicles on bigger farms"],
    roles: ["Farm worker / general farm hand", "Picker or packer (fruit, vegetables, flowers)", "Glasshouse or horticultural worker", "Packhouse operative", "Tractor driver (with experience)", "Groundsperson"],
    needs: {"experience": "None for picking, packing and glasshouse work.", "quals": "None to start. Spraying pesticides needs a certificate (such as PA1 and PA6), and driving tractors on roads needs the right licence category.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about seasonal farm and glasshouse work, and land-based courses, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Start with seasonal or glasshouse work", "d": "Picking, packing and glasshouse jobs need no experience and often lead to year-round work."}, {"t": "Show you are reliable and fit for physical work", "d": "Farms need people who turn up early every day, in all weathers."}, {"t": "Pick up tickets as you go", "d": "Employers often train good staff in tractor driving, forklift or spraying certificates."}, {"t": "Grow your career", "d": "Supervisor, machinery operator or a Level 2/3 agriculture or horticulture apprenticeship."}],
    links: [["National Careers Service – farm worker", "https://nationalcareers.service.gov.uk/job-profiles/farm-worker"], ["National Careers Service – horticultural worker", "https://nationalcareers.service.gov.uk/job-profiles/horticultural-worker"], ["Find an apprenticeship – agriculture and horticulture", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=agriculture&location=Margate&distance=30"]],
  },
  {
    id: "animal-care", name: "Animal Care", icon: "🐾", full: true,
    skills: { outdoors: 2, care: 1, cleaning: 1, reliable: 1, customer: 1 },
    jobwords: ["animal", "kennel", "dog", "groom", "veterinary", "vet", "cattery"],
    about: "Looking after animals in kennels, catteries, rescue centres, grooming salons, pet shops and vet practices. Jobs are often hands-on and early-starting, with lots of cleaning, feeding and exercising. Volunteering at an animal rescue is one of the best ways in, and many employers prefer people who have done it.",
    expect: ["Cleaning kennels and pens every day", "Feeding, walking and checking animals' health", "Weekend and holiday shifts", "Physical work, sometimes outdoors"],
    roles: ["Kennel or cattery assistant", "Animal care assistant (rescue centres)", "Dog groomer (trainee)", "Pet shop assistant", "Dog walker / day care assistant", "Veterinary care assistant"],
    needs: {"experience": "Helpful – volunteering with animals is the usual first step.", "quals": "None for assistant roles. Level 2 and 3 animal care courses are common. Veterinary nursing needs an approved Level 3 diploma or degree.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about animal care courses and volunteering, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Volunteer at an animal rescue", "d": "Rescue centres and charities often need volunteers for walking, cleaning and socialising animals."}, {"t": "Do a short course", "d": "A Level 2 animal care course or a dog grooming course makes your CV stronger."}, {"t": "Apply for kennel, cattery and pet shop roles", "d": "Mention any animals you have looked after, including your own pets."}, {"t": "Grow your career", "d": "Senior animal carer, qualified groomer, or train as a veterinary nurse through an apprenticeship."}],
    links: [["National Careers Service – animal care worker", "https://nationalcareers.service.gov.uk/job-profiles/animal-care-worker"], ["National Careers Service – kennel worker", "https://nationalcareers.service.gov.uk/job-profiles/kennel-worker"], ["National Careers Service – veterinary nurse", "https://nationalcareers.service.gov.uk/job-profiles/veterinary-nurse"], ["Find an apprenticeship – animal care", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=animal%20care&location=Margate&distance=30"]],
  },
  {
    id: "armed-forces", name: "Armed Forces", icon: "🎖️", full: true,
    skills: { team: 2, reliable: 2, manual: 1, safety: 1, forces: 1 },
    jobwords: ["army", "navy", "raf", "soldier", "reservist"],
    about: "Serving in the Army, Royal Navy, Royal Marines or RAF – full-time (Regular) or part-time (Reserves). There are hundreds of different jobs, from engineering and driving to chefs, medics and IT, and you are trained and paid from day one. Joining takes several stages: an online application, medical, fitness tests and an assessment centre.",
    expect: ["Basic training first, then training for your trade", "Fitness tests and a medical", "Living on base, travel and time away from home", "Strong teamwork and discipline"],
    roles: ["Army soldier (many trades)", "Royal Navy rating", "RAF aviator", "Royal Marines commando", "Army Reserve soldier (part-time)", "Officer (with extra requirements)"],
    needs: {"experience": "None. You are trained for your role.", "quals": "Most soldier roles need no qualifications; some trades ask for GCSEs. Army soldier applicants can apply for most roles until 42 years and 6 months – check the Rolefinder for your role. The Navy and RAF have their own rules.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about the Armed Forces Champion at your Jobcentre, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Check you can apply", "d": "Look at the age, medical, nationality and fitness rules on the official Army, Navy or RAF website for the role you want."}, {"t": "Get fit", "d": "Running, push-ups and sit-ups. The fitness test is a big part of the assessment."}, {"t": "Apply online and do the assessment", "d": "You will have a medical and an assessment centre with fitness tests and interviews."}, {"t": "Or try the Reserves first", "d": "Part-time Reserve service gives you training and pay alongside a normal job."}],
    links: [["British Army – age rules", "https://jobs.army.mod.uk/how-to-join/can-i-apply/age"], ["National Careers Service – soldier", "https://nationalcareers.service.gov.uk/job-profiles/soldier"], ["National Careers Service – Royal Navy rating", "https://nationalcareers.service.gov.uk/job-profiles/royal-navy-rating"], ["National Careers Service – RAF aviator", "https://nationalcareers.service.gov.uk/job-profiles/raf-airman-or-airwoman"]],
  },
  {
    id: "arts-media", name: "Arts & Media", icon: "🎨", full: true,
    skills: { creative: 2, computer: 1, english: 1, customer: 1 },
    jobwords: ["media", "photograph", "video", "artist", "theatre", "camera", "gallery", "museum", "curator"],
    about: "Creating and sharing art, film, photography, music, theatre and online content. East Kent has a lively arts scene, with galleries, theatres and festivals around Margate, Folkestone and Canterbury. Much of the work is freelance or project-based, so many people combine it with another job at first. A portfolio of your work matters more than qualifications.",
    expect: ["A mix of short contracts and freelance work", "Evenings and weekends around events and shows", "Building a portfolio and contacts", "Using cameras, editing software or stage equipment"],
    roles: ["Gallery or front-of-house assistant", "Photography or video assistant", "Stagehand / technical crew", "Content creator", "Arts or events assistant", "Media apprentice"],
    needs: {"experience": "A portfolio or showreel is usually more important than paid experience.", "quals": "None required. Creative courses and apprenticeships help you build skills and contacts.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about creative Skills Bootcamps and courses, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Build a portfolio", "d": "Photos, videos, designs or performances – put your best 5–10 pieces online or on your phone."}, {"t": "Volunteer at venues and festivals", "d": "Theatres, galleries and festivals across East Kent use volunteers. It is the best way to meet people."}, {"t": "Apply for front-of-house and assistant roles", "d": "Customer service jobs at venues get you inside the industry."}, {"t": "Grow your career", "d": "Take on freelance projects, specialise, or do a creative or media apprenticeship."}],
    links: [["National Careers Service – photographer", "https://nationalcareers.service.gov.uk/job-profiles/photographer"], ["National Careers Service – video editor", "https://nationalcareers.service.gov.uk/job-profiles/video-editor"], ["National Careers Service – stagehand", "https://nationalcareers.service.gov.uk/job-profiles/stagehand"], ["Kent Adult Education – Skills Bootcamps", "https://www.kentadulteducation.co.uk/learning-with-us/skills-bootcamps/"]],
  },
  {
    id: "beauty", name: "Hair & Beauty", folder: "Beauty & Therapy", icon: "💅", full: true,
    skills: { customer: 2, sales: 1, cleaning: 1, care: 1 },
    jobwords: ["beauty", "hair", "salon", "nail", "therapist", "barber", "hairdress", "stylist", "colourist", "make-up", "makeup", "lash", "brow"],
    notwords: ["occupational", "physio", "speech", "psycholog", "massage therapist in", "dog", "groom", "pet"],
    about: "Hair, beauty, nails and barbering in salons, spas, hotels and shops. Many people start as a salon junior or apprentice and train on the job. Lots of experienced therapists go on to work for themselves, but salons and spas employ juniors and apprentices. Customer service is at the heart of it – clients come back for the person as much as the treatment.",
    expect: ["On your feet with clients all day", "Weekend and late-evening appointments", "Keeping tools and the salon very clean", "Selling products and rebooking clients"],
    roles: ["Salon junior / assistant", "Apprentice hairdresser or barber", "Trainee beauty therapist", "Nail technician", "Spa receptionist", "Beauty counter adviser (retail)"],
    needs: {"experience": "None for salon junior and apprentice roles.", "quals": "Qualified roles usually need a Level 2 and then Level 3 qualification in hair or beauty. Apprenticeships let you train while you earn.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about hair and beauty courses and apprenticeships, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Start as a salon junior or receptionist", "d": "Washing hair, cleaning and booking clients teaches you how salons work."}, {"t": "Get qualified", "d": "A Level 2 hair, barbering or beauty course or apprenticeship, then Level 3."}, {"t": "Practise and build a portfolio", "d": "Photos of your work (with permission) help you get your next role."}, {"t": "Grow your career", "d": "Senior stylist or therapist, salon manager, or specialise in nails, make-up or spa treatments."}],
    links: [["National Careers Service – hairdresser", "https://nationalcareers.service.gov.uk/job-profiles/hairdresser"], ["National Careers Service – beauty therapist", "https://nationalcareers.service.gov.uk/job-profiles/beauty-therapist"], ["National Careers Service – nail technician", "https://nationalcareers.service.gov.uk/job-profiles/nail-technician"], ["Find an apprenticeship – hair and beauty", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=hair&location=Margate&distance=30"]],
  },
  {
    id: "childcare", name: "Childcare", icon: "🧸", full: true,
    skills: { children: 2, care: 2, team: 1, english: 1, reliable: 1 },
    jobwords: ["nursery", "childcare", "early years", "nanny", "playworker", "pre-school", "breakfast club", "after school", "preschool", "crèche", "creche"],
    notwords: ["legal", "solicitor"],
    about: "Caring for and helping young children learn and play – in nurseries, pre-schools, breakfast and after-school clubs, or as a nanny or childminder. It is rewarding and in demand. You can start as a nursery assistant without a qualification, but to progress you will need recognised early years qualifications. Everyone working with children needs an enhanced DBS check.",
    expect: ["Playing, reading and doing activities with children", "Changing nappies, feeding and keeping children safe", "Talking with parents every day", "Early starts or split shifts in clubs"],
    roles: ["Nursery assistant", "Pre-school or playgroup assistant", "Breakfast or after-school club worker", "Nanny", "Childminder (self-employed, registered)", "Early years apprentice"],
    needs: {"experience": "None for assistant roles, but volunteering with children helps.", "quals": "You can work as a nursery assistant without a qualification, but many settings want a Level 2 early years qualification. Room leaders and supervisors need a full and relevant Level 3 (Early Years Educator). Paediatric first aid is also needed.", "card": "Enhanced DBS check"},
    steps: [{"t": "Talk to your work coach", "d": "Ask about free early years courses – Level 3 may be free through Free Courses for Jobs if you are 19+ and eligible, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Get experience with children", "d": "Volunteer at a school, nursery, youth club or holiday club."}, {"t": "Apply for assistant and club roles", "d": "Breakfast and after-school clubs often need staff with no qualifications."}, {"t": "Get qualified", "d": "A Level 2 then Level 3 Early Years Educator course or apprenticeship. Check it says 'full and relevant'."}, {"t": "Grow your career", "d": "Room leader, deputy manager, or teaching assistant in a school."}],
    links: [["National Careers Service – nursery worker", "https://nationalcareers.service.gov.uk/job-profiles/nursery-worker"], ["National Careers Service – childminder", "https://nationalcareers.service.gov.uk/job-profiles/childminder"], ["Find an apprenticeship – early years", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=early%20years&location=Margate&distance=30"], ["GOV.UK – Free courses for jobs", "https://www.gov.uk/free-courses-for-jobs"]],
  },
  {
    id: "construction", name: "Construction", icon: "🏗️", full: true,
    skills: { manual: 2, safety: 2, trades: 2, team: 1, reliable: 1, driving: 1, machines: 1 },
    jobwords: ["labourer", "construction", "groundwork", "site ", "bricklay", "carpent", "joiner", "plaster", "scaffold", "decorat", "site operative", "groundworks operative", "multi trade", "multi-trade", "roofer", "steel fix", "building", "traffic marshal", "floor layer", "quantity surveyor", "telehandler", "surveyor"],
    about: "Building and repairing homes, roads, schools and everything in between. Most people start as a labourer or site operative, carrying materials, keeping the site clean and safe, and helping the trades. It is outdoor, physical and usually starts early (7–8am). Agencies supply a lot of the work around East Kent, so there are often short contracts while you build up experience.",
    expect: ["Early starts and outdoor work in all weathers", "Heavy lifting and lots of walking", "Personal protective equipment (boots, hi-vis, hard hat) on site at all times", "Often agency or contract work at first, then longer jobs"],
    roles: ["Labourer / site operative", "Groundworker", "Trainee bricklayer, carpenter or plasterer", "Painter and decorator", "Plant operator (dumper, roller)", "Traffic marshal"],
    needs: {
      experience: "None for labouring. Trades want training or an apprenticeship first.",
      quals: "To work on most sites you need a CSCS card. The green Labourer card needs a 1-day health and safety course plus the CITB Health, Safety & Environment test.",
      card: "CSCS card",
    },
    gaps: { safety: "Do the 1-day Level 1 Health & Safety in a Construction Environment course, then the CITB test. That gets you the green CSCS card.", trades: "Not needed to start as a labourer. Pick up a trade on site, then do a Skills Bootcamp or college course." },
    steps: [
      { t: "Ask your work coach about funded training", d: "From August 2026 the government can fund the CSCS card and test for eligible learners on qualifying courses. Skills Bootcamps in Kent have included Introduction to Construction and groundworks courses. Ask about a Sector-based Work Academy (SWAP) too." },
      { t: "Get the green CSCS Labourer card", d: "1-day Level 1 Health & Safety course, then pass the CITB test at a test centre (you need 47 out of 50). The card itself costs £36 if you pay yourself." },
      { t: "Buy or get given basic kit", d: "Safety boots, hi-vis and gloves. Some agencies and employers provide them. Ask your work coach about the Flexible Support Fund." },
      { t: "Register with construction agencies and apply", d: "Most entry-level work comes through agencies. Look for labourer and site operative jobs on our board." },
      { t: "Grow into a trade", d: "Once you are on site, ask to help a trade you like. A construction apprenticeship, Skills Bootcamp or college course gets you to the blue Skilled Worker card." },
    ],
    links: [
      ["CSCS – Labourer card", "https://www.cscs.uk.com/applying-for-cards/"],
      ["CITB Health, Safety & Environment test", "https://www.citb.co.uk/courses-and-qualifications/hse-test-and-cards/"],
      ["Kent Adult Education – Skills Bootcamps", "https://www.kentadulteducation.co.uk/learning-with-us/skills-bootcamps/"],
      ["Find an apprenticeship – construction", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=construction&location=Margate&distance=30"],
    ],
  },
  {
    id: "customer-services", name: "Customer Services", icon: "🎧", full: true,
    skills: { customer: 2, phone: 2, computer: 1, admin: 1 },
    jobwords: ["customer service", "customer advisor", "call centre", "contact centre", "customer care", "customer support", "service desk", "help desk", "helpdesk", "call handler", "customer adviser"],
    about: "Helping customers by phone, email, chat or face to face – sorting out orders, bookings, bills and problems. Almost every company needs customer service staff, from energy and phone companies to councils and online shops. It is a great starting point because the skills transfer to almost any other job.",
    expect: ["Lots of calls, emails or live chats", "Using computer systems while you talk", "Some difficult or upset customers", "Targets for how many people you help"],
    roles: ["Customer service adviser", "Call or contact centre agent", "Customer service assistant (shops)", "Help desk assistant", "Complaints handler", "Bookings or reservations agent"],
    needs: {"experience": "Usually none – any job dealing with the public counts.", "quals": "None required. Good spoken English and basic computer skills. Employers give full training on their systems.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about customer service SWAPs and digital skills courses, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Show your people skills", "d": "Shop, hospitality, care or volunteering experience all count. Give examples of helping someone."}, {"t": "Build your computer confidence", "d": "Free Essential Digital Skills courses if you are not used to typing and using systems."}, {"t": "Apply for adviser and assistant roles", "d": "Many contact centre jobs offer full training and regular hours."}, {"t": "Grow your career", "d": "Team leader, trainer, quality checker or a Level 2/3 customer service apprenticeship."}],
    links: [["National Careers Service – customer service assistant", "https://nationalcareers.service.gov.uk/job-profiles/customer-service-assistant"], ["National Careers Service – customer services manager", "https://nationalcareers.service.gov.uk/job-profiles/customer-services-manager"], ["Find an apprenticeship – customer service", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=customer%20service&location=Margate&distance=30"]],
  },
  {
    id: "education", name: "Education & Training", icon: "🎓", full: true,
    skills: { children: 2, english: 2, care: 1, computer: 1 },
    jobwords: ["teaching assistant", "learning support", "tutor", "invigilator", "midday", "lunchtime", "sen ", "send", "lunchtime supervisor", "special educational", "sensa", "teaching", "classroom", "teacher", "lecturer", "senco", "inclusion", "cover supervisor", "note taker", "behaviour support", "behaviour specialist", "semh"],
    about: "Helping children and adults learn – in schools, colleges and training centres. Most people start in support roles like teaching assistant, lunchtime supervisor or exam invigilator. There is no single required qualification for teaching assistants, but schools set their own requirements and everyone working with children needs an enhanced DBS check.",
    expect: ["School hours and term time", "Supporting small groups or one child", "Helping with reading, behaviour and activities", "Working closely with teachers"],
    roles: ["Teaching assistant", "Special educational needs (SEN) teaching assistant", "Lunchtime / midday supervisor", "Exam invigilator", "Learning support assistant (college)", "Cover supervisor"],
    needs: {"experience": "Experience with children (even volunteering) is a big advantage.", "quals": "No single required qualification. Schools usually ask for GCSE grade 4 (C) or above in English and maths. Level 2 or 3 Supporting Teaching and Learning courses help.", "card": "Enhanced DBS check"},
    steps: [{"t": "Talk to your work coach", "d": "Ask about teaching assistant courses and English or maths if you need them, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Get experience with children", "d": "Volunteer to help with reading in a school, or at a youth or sports club."}, {"t": "Check your English and maths", "d": "Free Functional Skills courses if you do not have GCSE grade 4/C."}, {"t": "Apply for support roles", "d": "Lunchtime supervisor and invigilator jobs are a common first step. Look on the Teaching Vacancies service."}, {"t": "Grow your career", "d": "Teaching assistant apprenticeship (Level 3), higher level TA, or train to teach."}],
    links: [["National Careers Service – teaching assistant", "https://nationalcareers.service.gov.uk/job-profiles/teaching-assistant"], ["Teaching Vacancies (GOV.UK)", "https://teaching-vacancies.service.gov.uk/"], ["Find an apprenticeship – teaching assistant", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=teaching%20assistant&location=Margate&distance=30"]],
  },
  {
    id: "engineering", name: "Engineering", icon: "⚙️", full: true,
    skills: { trades: 2, machines: 2, numbers: 1, safety: 1 },
    jobwords: ["engineer", "technician", "mechanic", "electrician", "fitter", "maintenance engineer", "maintenance technician", "maintenance fitter", "maintenance electrician", "refrigeration", "mechanical", "electrical engineer", "welder", "fabricator", "cnc"],
    notwords: ["pharmacy", "pathology", "laboratory", "lab technician", "dental", "veterinary", "decontamination", "service desk", "software", "network", "it ", "qc ", "dental technician", "kitchen fitter", "nail"],
    about: "Designing, building, fixing and maintaining machines, vehicles, buildings and systems. In East Kent there is engineering work in manufacturing, ports, energy, food production and vehicle repair. Most people get in through an apprenticeship or by starting as an operative and training up. Free Level 2 engineering and manufacturing courses are available for eligible adults.",
    expect: ["Hands-on work with tools and machines", "Health and safety rules on every job", "Fault-finding and problem-solving", "Shift work in factories"],
    roles: ["Engineering operative", "Maintenance assistant", "Trainee mechanic / vehicle technician", "Welder or fabricator (trainee)", "CNC machine operator", "Engineering apprentice"],
    needs: {"experience": "None for operative and apprentice roles.", "quals": "Apprenticeships often ask for GCSE maths and English. Free Level 2 engineering and manufacturing courses can get you started.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about free Level 2 engineering courses and engineering SWAPs, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Start as an operative or apprentice", "d": "Operative roles train you on machines. Apprenticeships give you a full qualification."}, {"t": "Show practical skills", "d": "Fixing cars, bikes or things at home counts. Mention any tools you use."}, {"t": "Get your maths up to standard", "d": "Free Functional Skills maths if you need it for an apprenticeship."}, {"t": "Grow your career", "d": "Maintenance technician, then specialise in electrical, mechanical or welding."}],
    links: [["National Careers Service – engineering operative", "https://nationalcareers.service.gov.uk/job-profiles/engineering-operative"], ["National Careers Service – maintenance fitter", "https://nationalcareers.service.gov.uk/job-profiles/maintenance-fitter"], ["National Careers Service – motor mechanic", "https://nationalcareers.service.gov.uk/job-profiles/motor-mechanic"], ["Find an apprenticeship – engineering", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=engineering&location=Margate&distance=30"]],
  },
  {
    id: "design", name: "Design", icon: "✏️", full: true,
    skills: { creative: 2, computer: 2, english: 1 },
    jobwords: ["design", "designer", "cad", "graphic"],
    about: "Creating how things look and work – logos, websites, packaging, interiors and products. Most work is on a computer using design software. It is competitive, so a strong portfolio is the key to getting in, and many designers start as juniors, apprentices or freelancers.",
    expect: ["Working to a brief and deadlines", "Using software like Canva, Adobe or CAD", "Changes and feedback from clients", "Office, hybrid or freelance work"],
    roles: ["Junior graphic designer", "Design assistant", "Print or sign-making assistant", "CAD technician (trainee)", "Content designer", "Design apprentice"],
    needs: {"experience": "A portfolio of your designs is what employers look at.", "quals": "None required for junior roles, but design courses and apprenticeships help you build the portfolio.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about creative and digital Skills Bootcamps, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Learn the tools", "d": "Start free with Canva, then try free trials or free alternatives to Adobe software."}, {"t": "Build a portfolio", "d": "Design logos, posters or menus for local clubs and charities."}, {"t": "Apply for junior and print shop roles", "d": "Print and sign shops are a good way in to hands-on design work."}, {"t": "Grow your career", "d": "Graphic designer, then specialise in branding, web or product design."}],
    links: [["National Careers Service – graphic designer", "https://nationalcareers.service.gov.uk/job-profiles/graphic-designer"], ["National Careers Service – CAD technician", "https://nationalcareers.service.gov.uk/job-profiles/cad-technician"], ["National Careers Service – interior designer", "https://nationalcareers.service.gov.uk/job-profiles/interior-designer"], ["Kent Adult Education – Skills Bootcamps", "https://www.kentadulteducation.co.uk/learning-with-us/skills-bootcamps/"]],
  },
  {
    id: "energy", name: "Energy, Utilities & Environment", icon: "⚡", full: true,
    skills: { trades: 2, safety: 2, driving: 1, manual: 1 },
    jobwords: ["energy", "water", "utility", "utilities", "meter", "wind", "solar", "environment", "ecologist", "ecology"],
    about: "Keeping the power, gas and water flowing – and building the clean energy of the future. East Kent has offshore wind farms with operations bases at Ramsgate, as well as electricity, gas and water networks that need engineers, labourers and office staff. Many roles are filled through apprenticeships and on-the-job training.",
    expect: ["Outdoor and on-site work", "Strict safety rules", "Call-outs and shift work in some roles", "Driving between sites"],
    roles: ["Utilities labourer / operative", "Meter installer (trainee)", "Water network operative", "Wind turbine technician (trainee)", "Customer service for energy companies", "Utilities apprentice"],
    needs: {"experience": "None for operative and apprentice roles.", "quals": "Depends on the role. A driving licence is often needed. Offshore wind needs specific safety training (such as GWO) and a medical.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about utilities, construction and green skills courses, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Get a CSCS card if you want site work", "d": "Many utilities sites need one. See the Construction guide for how."}, {"t": "Apply for operative and apprentice roles", "d": "Electricity, gas and water companies train new starters."}, {"t": "Get your driving licence", "d": "Lots of utilities jobs involve driving a van between sites."}, {"t": "Grow your career", "d": "Technician, engineer or specialist in renewables like wind and solar."}],
    links: [["National Careers Service – wind turbine technician", "https://nationalcareers.service.gov.uk/job-profiles/wind-turbine-technician"], ["National Careers Service – gas service technician", "https://nationalcareers.service.gov.uk/job-profiles/gas-service-technician"], ["National Careers Service – electrician", "https://nationalcareers.service.gov.uk/job-profiles/electrician"], ["Find an apprenticeship – energy and utilities", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=energy&location=Margate&distance=30"]],
  },
  {
    id: "facilities", name: "Cleaning & Facilities", folder: "Facilities Management", icon: "🏢", full: true,
    skills: { cleaning: 2, trades: 1, customer: 1, reliable: 1, safety: 1 },
    jobwords: ["facilities", "caretaker", "cleaner", "cleaning", "porter", "domestic", "handyperson", "handyman", "site maintenance", "housekeeping", "maintenance", "maintenance person", "maintenance operative", "maintenance assistant", "estates", "groundsperson", "grounds maintenance", "gardener"],
    notwords: ["maintenance engineer", "maintenance technician", "maintenance fitter", "maintenance electrician", "refrigeration", "kitchen porter"],
    about: "Keeping buildings clean, safe and working – offices, hospitals, schools, shops and hotels. Jobs include cleaning, caretaking, portering, security and maintenance. Most need no experience, there are lots of part-time hours (early mornings and evenings), and big employers offer training and progression.",
    expect: ["Early mornings or evenings around building hours", "Physical work and lots of walking", "Using cleaning chemicals safely", "Working alone or in small teams"],
    roles: ["Cleaner", "Caretaker", "Hospital or hotel porter", "Housekeeper", "Maintenance assistant", "Facilities assistant"],
    needs: {"experience": "None for most cleaning and portering jobs.", "quals": "None required. Training on chemicals and safety is given on the job. Schools need an enhanced DBS check.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about facilities and cleaning roles that fit your hours, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Start with cleaning or portering", "d": "Lots of part-time and early-morning jobs that fit around other commitments."}, {"t": "Show you are reliable and trustworthy", "d": "You often work alone in other people's buildings."}, {"t": "Pick up extra skills", "d": "Basic maintenance, health and safety or a Level 2 cleaning course."}, {"t": "Grow your career", "d": "Supervisor, caretaker, maintenance technician or facilities coordinator."}],
    links: [["National Careers Service – cleaner", "https://nationalcareers.service.gov.uk/job-profiles/cleaner"], ["National Careers Service – caretaker", "https://nationalcareers.service.gov.uk/job-profiles/caretaker"], ["National Careers Service – facilities manager", "https://nationalcareers.service.gov.uk/job-profiles/facilities-manager"]],
  },
  {
    id: "finance", name: "Financial Services", icon: "💷", full: true,
    skills: { numbers: 2, computer: 2, customer: 1, phone: 1, admin: 1 },
    jobwords: ["finance", "accounts", "bookkeep", "payroll", "insurance", "credit control", "accountant", "banking", "bank cashier", "finance assistant", "accounts payable", "accounts receivable", "legal cashier", "tax ", "audit", "paraplanner", "mortgage", "wealth manager", "book keeper", "revenue manager"],
    about: "Banking, insurance, accounts, payroll and pensions. Many jobs are customer-facing (helping people by phone or in branches) or admin-based (processing payments and records). Being careful with numbers and detail matters most. Bookkeeping qualifications such as AAT are a popular way in.",
    expect: ["Lots of computer and number work", "Accuracy and checking your work", "Strict rules on privacy and money", "Office hours, often hybrid"],
    roles: ["Customer service adviser (bank or insurance)", "Accounts assistant", "Payroll administrator", "Credit control assistant", "Bookkeeper (trainee)", "Finance apprentice"],
    needs: {"experience": "Often none for adviser and assistant roles.", "quals": "GCSE maths and English help. Bookkeeping or AAT courses open up accounts roles. Some jobs need a credit check.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about bookkeeping and maths courses, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Brush up your maths and Excel", "d": "Free Functional Skills maths and Essential Digital Skills courses."}, {"t": "Start in customer service or admin", "d": "Bank and insurance contact centres train new starters."}, {"t": "Get a bookkeeping qualification", "d": "An AAT or bookkeeping course leads to accounts assistant jobs."}, {"t": "Grow your career", "d": "Accounts or payroll specialist, then AAT Level 3/4 or an accountancy apprenticeship."}],
    links: [["National Careers Service – financial services adviser", "https://nationalcareers.service.gov.uk/job-profiles/financial-services-customer-adviser"], ["National Careers Service – bookkeeper", "https://nationalcareers.service.gov.uk/job-profiles/bookkeeper"], ["National Careers Service – payroll administrator", "https://nationalcareers.service.gov.uk/job-profiles/payroll-administrator"], ["Find an apprenticeship – accounts and finance", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=accounts&location=Margate&distance=30"]],
  },
  {
    id: "green", name: "Recycling & Green Jobs", folder: "Green, Recycling & Zero Carbon", icon: "♻️", full: true,
    skills: { manual: 2, safety: 1, driving: 1, trades: 1, outdoors: 1 },
    jobwords: ["recycling", "waste", "refuse", "green", "solar", "retrofit", "insulation", "environment"],
    notwords: ["greenhouse"],
    about: "Cutting waste and carbon: recycling and waste collection, making homes warmer (insulation and retrofit), solar panels, heat pumps and electric vehicle charging. It is a growing area, and many green jobs build on construction and trades skills. Councils and their contractors also employ waste and recycling crews.",
    expect: ["Outdoor and physical work", "Early starts on waste and recycling rounds", "Working in people's homes on retrofit jobs", "Safety training and protective kit"],
    roles: ["Refuse or recycling loader", "Recycling centre operative", "Insulation / retrofit installer (trainee)", "Solar installer's mate", "Street cleaner", "Green skills apprentice"],
    needs: {"experience": "None for loaders and operatives.", "quals": "None to start. Installers usually need construction or electrical qualifications. Adults 19+ without a Level 2 in building and construction can do one for free.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about green skills courses and free Level 2 building and construction courses, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Start with waste or recycling work", "d": "Council contractors hire loaders and operatives with no experience."}, {"t": "Get a CSCS card for site work", "d": "Needed for most retrofit and installation sites. See the Construction guide."}, {"t": "Train in a green skill", "d": "Insulation, retrofit, solar or heat pump courses and Skills Bootcamps."}, {"t": "Grow your career", "d": "Qualified installer, energy assessor or supervisor."}],
    links: [["National Careers Service – recycling officer", "https://nationalcareers.service.gov.uk/job-profiles/recycling-officer"], ["National Careers Service – solar panel installer", "https://nationalcareers.service.gov.uk/job-profiles/solar-panel-installer"], ["GOV.UK – Free courses for jobs", "https://www.gov.uk/free-courses-for-jobs"]],
  },
  {
    id: "health-care", name: "Health & Social Care", icon: "❤️", full: true,
    notwords: ["customer care", "caretaker", "skin care", "hair care", "pet care", "car care", "childcare", "child care", "aftercare", "careers", "nursery", "tutor", "teach"],
    skills: { care: 2, customer: 1, reliable: 2, team: 1, english: 1, driving: 1, safety: 1 },
    jobwords: ["carer", "support worker", "healthcare", "nursing assistant", "domiciliary", "senior carer", "hca", "residential", "personal assistant", "dental nurse", "dispenser", "pharmacy", "recovery worker", "outreach", "enabler", "family support", "family connections", "nursing", "nurse", "care worker", "care assistant", "reablement", "mental health", "therapy assistant", "physio", "health care assistant", "care professional", "care support", "live in care", "live-in care", "home care", "doctor", "gp ", "locum", "psychiatr", "anaesthet", "gastroenterolog", "geriatric", "maxillofacial", "critical care", "intensive care", "palliative", "emergency medicine", "obstetric", "immunolog", "neurophysiolog", "echocardiograph", "cardiac", "pharmacist", "optometrist", "optical", "audiolog", "occupational therap", "matron", "decontamination", "pathology", "phlebotom", "sample collector", "midwife", "paramedic", "clinical", "radiograph", "sonograph", "dietitian", "speech and language", "physiotherap", "psycholog", "counsellor", "general practitioner", "psychotherap", "wound", "social worker", "social work", "dermatolog", "acp", "anp", "urgent treatment", "care navigator", "care coordinator", "care co-ordinator", "complex care", "registered manager", "homecare"],
    about: "Helping people live as well and as independently as they can, in care homes, people's own homes (domiciliary care), supported living and hospitals. It is one of the biggest employers in East Kent and one of the easiest to start from scratch: most employers train new carers fully and pay you while you learn. The work is rewarding and steady, with plenty of part-time, full-time, day and night shifts.",
    expect: ["Helping people wash, dress, eat and move safely", "Shift work: early, late, nights and some weekends", "Home care usually needs a driving licence and a car", "Training and support in your first weeks, then more as you go"],
    roles: ["Care assistant / carer", "Support worker (learning disabilities, mental health)", "Home care (domiciliary) worker", "Healthcare assistant (hospital, NHS)", "Activities coordinator", "Senior carer (after experience)"],
    needs: {
      experience: "None. Many adverts say 'no experience needed, full training given'.",
      quals: "Nothing to start. You complete the Care Certificate in your first weeks, arranged by your employer. You need a DBS (criminal record) check, which the employer usually arranges and pays for.",
      card: "DBS check (employer arranges)",
    },
    gaps: { care: "No qualification needed: employers train you with the Care Certificate. Caring for a family member or volunteering is great to mention.", driving: "Only needed for home care. Care homes and hospitals do not need a licence." },
    steps: [
      { t: "Ask your work coach about a care SWAP", d: "A Sector-based Work Academy gives you up to 6 weeks of training, a work placement and a guaranteed interview, and you stay on benefits. Health & social care Skills Bootcamps also run in Kent." },
      { t: "Think about which setting suits you", d: "Care home (fixed place, team around you), home care (driving, more independent), or hospital healthcare assistant (NHS, busier)." },
      { t: "Apply to jobs that say 'full training given'", d: "Look at the care jobs on our board. Mention any caring you have done, including for family." },
      { t: "Do the Care Certificate in your first weeks", d: "Your employer arranges it. It covers 15 standards such as safeguarding, dignity and moving people safely." },
      { t: "Grow your career", d: "With experience: Level 2 and 3 Diploma in Adult Care, senior carer, then nursing associate or nursing through an apprenticeship." },
    ],
    links: [
      ["GOV.UK – starting out in care (new to care)", "https://www.gov.uk/government/publications/care-workforce-pathway-for-adult-social-care/new-to-care-role-category"],
      ["Care Certificate explained", "https://www.skillsforcare.org.uk/Developing-your-workforce/Care-Certificate/Care-Certificate.aspx"],
      ["NHS – healthcare support worker", "https://www.healthcareers.nhs.uk/explore-roles/wider-healthcare-team/roles-wider-healthcare-team/clinical-support-staff/healthcare-assistant"],
      ["Kent Adult Education – Skills Bootcamps", "https://www.kentadulteducation.co.uk/learning-with-us/skills-bootcamps/"],
    ],
  },
  {
    id: "hospitality", name: "Hospitality", icon: "🍽️", full: true,
    skills: { customer: 2, food: 2, team: 1, cash: 1, reliable: 1 },
    jobwords: ["waiter", "waitress", "chef", "kitchen", "barista", "hospitality", "front of house", "hotel", "catering", "waiting staff", "food & beverage", "food and beverage", "f&b", "host", "housekeep", "room attendant", "pot wash", "dishwash", "sous chef", "commis", "cook", "bar team", "bar staff", "bartender", "bar person", "bar assistant", "bar supervisor", "crew member"],
    notwords: ["surveyor", "kitchen design", "kitchen fitter", "kitchen sales", "host family"],
    about: "Pubs, restaurants, cafés, hotels and takeaways. With the coast and tourism, East Kent has lots of hospitality work, especially in spring and summer. Most jobs need no experience and training is given. Hours are flexible – great around other commitments – but usually include evenings and weekends.",
    expect: ["Busy, fast-paced shifts", "Evenings, weekends and bank holidays", "On your feet all day", "Free or cheap meals on shift at many places"],
    roles: ["Bar staff / team member", "Waiter or waitress", "Kitchen porter", "Barista", "Commis chef", "Hotel room attendant or receptionist"],
    needs: {"experience": "None for most front-of-house, kitchen porter and team member roles.", "quals": "None required. A Level 2 Food Hygiene certificate helps for kitchen work. Running a pub needs a personal licence later on.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about hospitality SWAPs and food hygiene courses, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Get a Food Hygiene Level 2 certificate", "d": "Short and often online. Useful for any kitchen or café job."}, {"t": "Apply for team member and kitchen porter roles", "d": "Seasonal summer and Christmas jobs often become permanent."}, {"t": "Be flexible with hours", "d": "Evening and weekend availability is the biggest thing employers want."}, {"t": "Grow your career", "d": "Supervisor, chef, then manager. Hospitality apprenticeships train you while you earn."}],
    links: [["National Careers Service – chef", "https://nationalcareers.service.gov.uk/job-profiles/chef"], ["National Careers Service – waiter", "https://nationalcareers.service.gov.uk/job-profiles/waiter"], ["Find an apprenticeship – hospitality and catering", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=hospitality&location=Margate&distance=30"]],
  },
  {
    id: "it", name: "IT & Digital", folder: "IT & Communications", icon: "📶", full: true,
    skills: { it: 2, computer: 2, customer: 1, phone: 1 },
    jobwords: ["it ", "ict", "helpdesk", "digital", "developer", "network engineer", "network support", "network administrator", "service desk", "it support", "it technician", "data analyst", "business analyst", "systems analyst", "business systems", "product owner", "analyst", "crm", "software", "cyber", "infrastructure", "computer science", "systems support", "it engineer", "it manager", "it director", "it consultant"],
    about: "Supporting and building the technology everyone uses – fixing computers, setting up networks, helping users and writing software. Many people start in IT support, answering help desk calls and fixing everyday problems. You can learn a lot for free online, and certificates and Skills Bootcamps can count as much as a degree.",
    expect: ["Solving problems for other staff or customers", "Lots of learning as technology changes", "Help desk calls, emails and tickets", "Office, hybrid or remote working"],
    roles: ["IT support / help desk assistant", "Junior business analyst / business analyst apprentice", "IT technician (schools and businesses)", "Junior web developer", "Data entry and IT admin", "Network support apprentice", "Software development apprentice"],
    needs: {"experience": "Not always – fixing computers for friends and family, or personal projects, count.", "quals": "Not always required. Free online courses, certificates and Skills Bootcamps in digital skills are common routes. Apprenticeships often ask for GCSE maths.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about digital Skills Bootcamps and IT courses, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Learn for free online", "d": "Free courses in IT support, coding and cyber security are available from big tech companies and colleges."}, {"t": "Build something", "d": "A simple website, fixing old laptops, or helping a club with its tech – put it on your CV."}, {"t": "Apply for help desk and technician roles", "d": "Schools, councils and local IT firms hire support staff."}, {"t": "Or move into business analysis", "d": "Business analysts work out what a team or customer needs and how systems can help. Admin, customer service and IT support experience all lead in. Routes include a Level 4 Business Analyst apprenticeship or the BCS Foundation Certificate in Business Analysis."}, {"t": "Grow your career", "d": "Second-line support, business analysis, networks, cyber security or software development."}],
    links: [["National Careers Service – IT support technician", "https://nationalcareers.service.gov.uk/job-profiles/it-support-technician"], ["National Careers Service – web developer", "https://nationalcareers.service.gov.uk/job-profiles/web-developer"], ["Find an apprenticeship – IT and digital", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=IT&location=Margate&distance=30"], ["Find an apprenticeship – business analyst", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=business%20analyst&location=Margate&distance=30"], ["Kent Adult Education – Skills Bootcamps", "https://www.kentadulteducation.co.uk/learning-with-us/skills-bootcamps/"]],
  },
  {
    id: "leisure", name: "Leisure & Tourism", icon: "🌴", full: true,
    skills: { customer: 2, team: 1, fitness: 1, cash: 1, reliable: 1 },
    jobwords: ["leisure", "tourism", "holiday", "lifeguard", "attraction", "bowl", "cinema", "visitor", "santa", "grotto", "elf", "events assistant", "travel agent", "travel consultant", "wedding", "events coordinator"],
    about: "Helping people enjoy their free time – leisure centres, holiday parks, attractions, cinemas, bowling, museums and the seaside. East Kent's coast means lots of seasonal work, plus year-round jobs in leisure centres. Most roles need no experience, and some (like lifeguarding) come with qualifications you can train for.",
    expect: ["Weekends, school holidays and evenings", "Busy summers and quieter winters", "Lots of customer contact", "Some outdoor work"],
    roles: ["Leisure centre assistant", "Lifeguard", "Holiday park team member", "Attraction or ride operator", "Cinema or bowling team member", "Visitor services assistant (museums and heritage)"],
    needs: {"experience": "None for most team member roles.", "quals": "None for most roles. Pool lifeguards need the National Pool Lifeguard Qualification (NPLQ).", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about seasonal leisure work and lifeguard courses, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Apply early for summer jobs", "d": "Holiday parks and attractions start recruiting in late winter and spring."}, {"t": "Show great customer service", "d": "Retail and hospitality experience transfers directly."}, {"t": "Get a qualification like the NPLQ", "d": "Lifeguarding opens up better-paid leisure centre jobs."}, {"t": "Grow your career", "d": "Supervisor, duty manager or a Leisure Team Member apprenticeship."}],
    links: [["National Careers Service – leisure centre assistant", "https://nationalcareers.service.gov.uk/job-profiles/leisure-centre-assistant"], ["National Careers Service – lifeguard", "https://nationalcareers.service.gov.uk/job-profiles/lifeguard"], ["National Careers Service – outdoor activities instructor", "https://nationalcareers.service.gov.uk/job-profiles/outdoor-activities-instructor"]],
  },
  {
    id: "life-sciences", name: "Science & Laboratories", folder: "Life Sciences & Biotech", icon: "🧪", full: true,
    skills: { safety: 2, numbers: 1, computer: 1, machines: 1, english: 1 },
    jobwords: ["laboratory", "lab ", "science", "biotech", "quality", "pharmaceutical"],
    notwords: ["computer science"],
    about: "Science that improves health – medicines, testing, research and medical products. East Kent has a science park at Discovery Park in Sandwich, home to a range of science and technology businesses. Lab technician jobs often ask for science qualifications, but production, cleanroom, stores and admin roles in science companies can be open to new starters.",
    expect: ["Following exact procedures and recording everything", "Strict hygiene and safety rules", "Lab coats and protective kit", "Shift work in production"],
    roles: ["Laboratory assistant / technician (trainee)", "Production or cleanroom operative", "Quality control assistant", "Stores and logistics operative", "Science company admin", "Laboratory apprentice"],
    needs: {"experience": "None for operative roles. Lab roles usually want science study.", "quals": "Lab technicians usually need GCSE science and maths, and often a Level 3 (A levels, BTEC) – or a laboratory technician apprenticeship.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about science courses and Level 3 qualifications – these may be free through Free Courses for Jobs, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Start in production, stores or admin", "d": "Getting into a science company in any role helps you move into labs later."}, {"t": "Check your science and maths", "d": "Free Functional Skills maths, and adult science courses at local colleges."}, {"t": "Apply for lab apprenticeships", "d": "Laboratory technician apprenticeships train you while you earn."}, {"t": "Grow your career", "d": "Lab technician, quality specialist, then scientist through higher apprenticeships."}],
    links: [["National Careers Service – laboratory technician", "https://nationalcareers.service.gov.uk/job-profiles/laboratory-technician"], ["Find an apprenticeship – laboratory and science", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=laboratory&location=Margate&distance=30"], ["GOV.UK – Free courses for jobs", "https://www.gov.uk/free-courses-for-jobs"]],
  },
  {
    id: "logistics", name: "Logistics & Freight Transport", icon: "🚚", full: true,
    skills: { driving: 2, reliable: 2, stock: 1, manual: 1, safety: 1 },
    jobwords: ["driver", "delivery", "hgv", "logistics", "courier", "freight", "transport", "van", "postperson", "postman", "postwoman", "postal", "royal mail", "delivery driver", "multi drop", "van driver", "class 1", "class 2"],
    notwords: ["bus driver", "coach driver", "train driver"],
    about: "Moving goods by road, sea and rail. East Kent sits on the main route to Europe through the Port of Dover and the Channel Tunnel, so there is lots of driving and freight work. You can drive vans up to 3.5 tonnes on a normal car licence. Lorry (HGV) drivers are always in demand, and free HGV Skills Bootcamps can get you qualified.",
    expect: ["Early starts and long days", "Working alone on the road", "Loading and unloading", "Following driving hours rules"],
    roles: ["Delivery van driver", "Multi-drop / courier driver", "HGV driver (after training)", "Driver's mate", "Transport or freight administrator", "Port and logistics operative"],
    needs: {"experience": "None for driver's mate and many van jobs. A clean licence history helps.", "quals": "A full UK car licence for vans. HGV drivers need a lorry licence and the Driver CPC, plus 35 hours of training every 5 years to keep it.", "card": "Full driving licence"},
    steps: [{"t": "Talk to your work coach", "d": "Ask about a free HGV Skills Bootcamp – these cover the provisional licence, medical and the Driver CPC tests, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Start with van or driver's mate work", "d": "Van delivery jobs only need a car licence and get you experience."}, {"t": "Keep your licence clean", "d": "Points can stop you getting driving jobs or insurance."}, {"t": "Get your HGV licence", "d": "A Skills Bootcamp is free if you have a full car licence and meet the provider's criteria."}, {"t": "Grow your career", "d": "HGV Class 1 (articulated), transport planner or transport manager."}],
    links: [["GOV.UK – become a lorry or bus driver", "https://www.gov.uk/become-lorry-bus-driver/getting-qualified"], ["GOV.UK – HGV Skills Bootcamps", "https://www.gov.uk/training-hgv/skills-bootcamps"], ["National Careers Service – HGV driver", "https://nationalcareers.service.gov.uk/job-profiles/large-goods-vehicle-driver"], ["National Careers Service – delivery van driver", "https://nationalcareers.service.gov.uk/job-profiles/delivery-van-driver"]],
  },
  {
    id: "manufacturing", name: "Manufacturing", icon: "🏭", full: true,
    skills: { machines: 2, reliable: 2, safety: 1, manual: 1, team: 1 },
    jobwords: ["production", "manufactur", "machine operative", "production operative", "assembly", "factory", "powder coat", "coating operative", "machine operat", "packing operative", "line operative", "food production", "bakery operative", "machinist", "machine minder"],
    about: "Making things – food, packaging, parts, coatings, furniture and much more – in factories and workshops. Many East Kent manufacturers hire production operatives with no experience and train them on the job. Shifts can include nights and weekends, often with extra pay. Free Level 2 engineering and manufacturing courses are available for eligible adults.",
    expect: ["Working on a production line or machine", "Repetitive tasks and quality checks", "Shift patterns, sometimes nights", "Protective clothing and strict hygiene in food factories"],
    roles: ["Production operative", "Machine operator", "Packer / packing operative", "Quality checker", "Forklift driver (after training)", "Manufacturing apprentice"],
    needs: {"experience": "None for production and packing roles.", "quals": "None to start. Employers train you on machines and safety. Free Level 2 manufacturing courses help you move up.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about manufacturing SWAPs and free Level 2 courses, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Apply for production operative roles", "d": "Agencies and factories hire all year, especially before Christmas."}, {"t": "Show you are reliable on shifts", "d": "Turning up for every shift is what factories value most."}, {"t": "Learn more machines", "d": "Ask to train on different lines, forklifts or quality checks."}, {"t": "Grow your career", "d": "Team leader, setter, maintenance or a manufacturing apprenticeship."}],
    links: [["National Careers Service – engineering operative", "https://nationalcareers.service.gov.uk/job-profiles/engineering-operative"], ["National Careers Service – CNC machinist", "https://nationalcareers.service.gov.uk/job-profiles/cnc-machinist"], ["Find an apprenticeship – manufacturing", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=manufacturing&location=Margate&distance=30"], ["GOV.UK – Free courses for jobs", "https://www.gov.uk/free-courses-for-jobs"]],
  },
  {
    id: "oil-gas", name: "Oil & Gas", icon: "🛢️", full: true,
    skills: { safety: 2, trades: 2, machines: 1, manual: 1 },
    jobwords: ["oil", "gas", "offshore", "petroleum"],
    notwords: ["gas engineer", "gas safe", "heating"],
    about: "Producing oil and gas, mostly offshore in the North Sea. There are no oil and gas sites in East Kent, so this usually means working away – often two or three weeks offshore, then the same time at home. Many of the same skills and safety tickets are used in offshore wind, which does have bases at Ramsgate.",
    expect: ["Long shifts and weeks away from home", "Helicopter travel to platforms", "Very strict safety rules", "Physical, hands-on work"],
    roles: ["Offshore steward or catering crew", "Roustabout / deckhand (entry level)", "Scaffolder or rigger (with tickets)", "Technician or mechanic (with trade skills)", "Offshore wind technician (trainee)", "Onshore support and logistics"],
    needs: {"experience": "Most entry roles want a trade or offshore experience. Catering and stewarding are the usual way in.", "quals": "You need an offshore medical (OEUK), the BOSIET safety course and usually MIST before working offshore. A trade qualification helps a lot.", "card": "Offshore medical + BOSIET"},
    steps: [{"t": "Talk to your work coach", "d": "Ask about whether offshore training could be funded – these courses are expensive, so check before paying, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Get a trade first", "d": "Scaffolding, electrical, mechanical or catering skills are what offshore employers hire."}, {"t": "Consider offshore wind closer to home", "d": "Wind farm work uses similar tickets and is based nearer East Kent."}, {"t": "Get your medical and safety tickets", "d": "OEUK medical, then BOSIET and MIST – only once you have a job offer or strong lead."}, {"t": "Grow your career", "d": "Technician, supervisor or specialist roles."}],
    links: [["National Careers Service – offshore drilling worker", "https://nationalcareers.service.gov.uk/job-profiles/offshore-drilling-worker"], ["National Careers Service – wind turbine technician", "https://nationalcareers.service.gov.uk/job-profiles/wind-turbine-technician"]],
  },
  {
    id: "passenger-transport", name: "Passenger Transport", icon: "🚌", full: true,
    skills: { driving: 2, customer: 2, reliable: 1, safety: 1 },
    jobwords: ["bus driver", "coach driver", "taxi", "rail", "train driver", "train conductor", "train guard", "train manager", "passenger", "station"],
    about: "Getting people where they need to go – buses, coaches, trains and taxis. Bus companies in Kent recruit trainee drivers with no experience and pay for your bus (PCV) licence while you train. Taxi and private hire drivers are licensed by the local council. Rail companies also hire station and on-train staff.",
    expect: ["Early, late and weekend shifts", "Dealing with the public all day", "Safe, careful driving", "Uniform and set routes"],
    roles: ["Trainee bus driver", "Coach driver", "Taxi or private hire driver", "Station or platform assistant", "Train conductor / guard", "Community transport driver"],
    needs: {"experience": "None for trainee bus driver roles – you are trained.", "quals": "A full UK car licence. Bus companies train you for the PCV licence (in Kent, training has been 6–8 weeks, paid). Thanet taxi drivers must be 21+, have held a full licence for over 12 months, and pass the council's English and knowledge tests and an enhanced DBS check.", "card": "Full driving licence"},
    steps: [{"t": "Talk to your work coach", "d": "Ask about trainee bus driver vacancies and help with costs, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Check your licence", "d": "You need a full UK car licence. Fewer points makes you more likely to be accepted."}, {"t": "Apply for a paid trainee bus driver role", "d": "The bus company pays for your training and licence while you earn."}, {"t": "Or apply for a taxi licence", "d": "Pass the council's English and knowledge tests, then apply with your DBS."}, {"t": "Grow your career", "d": "Coach driving, driver trainer, inspector, or train driver."}],
    links: [["National Careers Service – bus or coach driver", "https://nationalcareers.service.gov.uk/job-profiles/bus-or-coach-driver"], ["National Careers Service – taxi driver", "https://nationalcareers.service.gov.uk/job-profiles/taxi-driver"], ["National Careers Service – train conductor", "https://nationalcareers.service.gov.uk/job-profiles/train-conductor"], ["Thanet Council – private hire driver licence", "https://www.thanet.gov.uk/info-pages/private-hire-drivers-information/"]],
  },
  {
    id: "public-sector", name: "Public Sector", icon: "🏛️", full: true,
    skills: { admin: 1, customer: 1, computer: 1, english: 1, phone: 1 },
    jobwords: ["council", "civil service", "county", "government", "nhs", "police", "library", "trading standards", "civil servant", "administrative officer", "dwp", "hmrc", "police staff", "pcso"],
    about: "Working for the public – councils, the Civil Service (including the DWP and HMRC), the NHS, police and other public bodies. Jobs range from admin and customer service to outdoor work and caring roles. Public sector jobs often offer good pensions, holidays and training. Applications usually ask you to give examples of your skills (behaviours), so it pays to prepare.",
    expect: ["Clear rules and procedures", "Structured applications and interviews", "Good training and benefits", "Office, community or outdoor work"],
    roles: ["Administrative assistant / officer", "Customer service adviser (council or DWP)", "Police community support officer", "Housing assistant", "Library assistant", "Street cleaning or grounds operative"],
    needs: {"experience": "Often none for entry roles.", "quals": "Varies. Many admin roles ask for GCSE English and maths. Some roles need security checks or a driving licence.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about public sector vacancies and how to answer behaviour questions, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Look on Civil Service Jobs and council websites", "d": "Kent County Council, local district councils and the NHS all advertise regularly."}, {"t": "Prepare examples", "d": "Applications ask for examples like 'working together' or 'delivering at pace'. Use the STAR method."}, {"t": "Apply for entry roles", "d": "Administrative assistant and officer roles are a common first step."}, {"t": "Grow your career", "d": "Promotion through grades, and apprenticeships in many public sector roles."}],
    links: [["Civil Service Jobs", "https://www.civilservicejobs.service.gov.uk/"], ["National Careers Service – Civil Service admin officer", "https://nationalcareers.service.gov.uk/job-profiles/civil-service-administrative-officer"], ["National Careers Service – PCSO", "https://nationalcareers.service.gov.uk/job-profiles/police-community-support-officer"], ["National Careers Service – housing officer", "https://nationalcareers.service.gov.uk/job-profiles/housing-officer"]],
  },
  {
    id: "recruitment", name: "Recruitment & HR", folder: "Recruitment Agencies", icon: "🤝", full: true,
    skills: { phone: 2, sales: 2, computer: 1, customer: 1 },
    jobwords: ["recruitment", "recruiter", "resourcer", "recruitment consultant", "hr ", "hr consultant", "hr administrator", "hr advisor", "hr assistant", "human resources", "people advisor", "talent", "employee relations", "learning & development", "learning and development"],
    about: "Matching people to jobs. Recruitment agencies find staff for employers – temporary, contract and permanent. Entry roles involve lots of phone calls, finding candidates online and building relationships. It is target-driven and pay often includes commission. Sales, customer service and hospitality experience transfers well.",
    expect: ["Lots of phone calls and messages", "Targets and commission", "Using job boards and databases", "Fast-paced office work"],
    roles: ["Recruitment resourcer", "Trainee recruitment consultant", "Recruitment administrator", "Temp desk coordinator", "In-house recruitment assistant", "Recruitment apprentice"],
    needs: {"experience": "None – agencies train new starters. Sales or customer service experience helps.", "quals": "None required. Confidence on the phone and good organisation matter most.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about recruitment roles and phone confidence, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Show your people skills", "d": "Customer service, sales and hospitality experience all count."}, {"t": "Get comfortable on the phone", "d": "Most of the job is talking to candidates and clients."}, {"t": "Apply for resourcer and trainee consultant roles", "d": "Local agencies often hire people with no recruitment background."}, {"t": "Grow your career", "d": "Consultant, senior consultant, then manager or specialist."}],
    links: [["National Careers Service – recruitment consultant", "https://nationalcareers.service.gov.uk/job-profiles/recruitment-consultant"], ["Find an apprenticeship – recruitment", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=recruitment&location=Margate&distance=30"]],
  },
  {
    id: "retail", name: "Retail", icon: "🛍️", full: true,
    skills: { customer: 2, cash: 1, stock: 1, team: 1, sales: 1, reliable: 1 },
    jobwords: ["retail", "sales assistant", "customer assistant", "shop", "cashier", "checkout", "store assistant", "shop assistant", "night pack", "night fill", "sales advisor", "sales associate", "retail assistant", "store colleague", "till", "merchandiser", "store manager"],
    notwords: ["legal cashier"],
    about: "Selling and serving in shops – supermarkets, high street stores, retail parks and online warehouses. Retail is one of the biggest employers in East Kent, with lots of part-time hours and extra jobs before Christmas. No experience is needed for most roles, and it builds skills (customer service, cash handling, teamwork) that transfer to almost any job.",
    expect: ["Serving customers and using tills", "Filling shelves and tidying displays", "Weekends, evenings and bank holidays", "Busy times like Christmas and sales"],
    roles: ["Sales or customer assistant", "Checkout operator", "Stock / replenishment assistant", "Night-fill colleague", "Online order picker", "Supervisor (after experience)"],
    needs: {"experience": "None for most roles.", "quals": "None required. Training is given on the job.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about retail SWAPs and seasonal jobs, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Apply for seasonal jobs", "d": "Christmas temp roles start being advertised in autumn and often turn permanent."}, {"t": "Show friendly customer service", "d": "Any job or volunteering dealing with people counts."}, {"t": "Be flexible with hours", "d": "Weekend and evening availability makes a big difference."}, {"t": "Grow your career", "d": "Supervisor, department manager, store manager, or a retail apprenticeship."}],
    links: [["National Careers Service – sales assistant", "https://nationalcareers.service.gov.uk/job-profiles/sales-assistant"], ["National Careers Service – retail manager", "https://nationalcareers.service.gov.uk/job-profiles/retail-manager"], ["Find an apprenticeship – retail", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=retail&location=Margate&distance=30"]],
  },
  {
    id: "sales", name: "Sales", icon: "📈", full: true,
    skills: { sales: 2, customer: 2, phone: 1, numbers: 1 },
    jobwords: ["sales", "business development", "telesales", "account manager", "account executive", "sales executive", "sales advisor", "sales consultant"],
    about: "Selling products and services – by phone, face to face or online. Many sales jobs pay a basic wage plus commission, so the better you do, the more you earn. Field sales roles usually need a driving licence. It suits confident people who like talking to others and hitting targets.",
    expect: ["Targets and commission", "Lots of calls, meetings or messages", "Dealing with rejection", "Driving to customers in field roles"],
    roles: ["Sales assistant / advisor", "Telesales executive", "Field sales representative", "Business development trainee", "Car sales executive", "Sales apprentice"],
    needs: {"experience": "Often none – retail and customer service experience counts.", "quals": "None required. A full driving licence for field sales.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about sales roles that suit you, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Show results", "d": "If you have sold anything or hit targets in a shop or bar, put the numbers on your CV."}, {"t": "Practise talking about products", "d": "Confidence and listening to the customer matter more than talking fast."}, {"t": "Apply for telesales or in-store sales", "d": "These train new starters and lead to field sales."}, {"t": "Grow your career", "d": "Senior sales, account manager or sales manager."}],
    links: [["National Careers Service – sales representative", "https://nationalcareers.service.gov.uk/job-profiles/sales-representative"], ["Find an apprenticeship – sales", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=sales&location=Margate&distance=30"]],
  },
  {
    id: "security", name: "Security", icon: "🛡️", full: true,
    skills: { security: 2, reliable: 2, customer: 1, safety: 1 },
    jobwords: ["security", "door supervisor", "steward", "cctv", "patrol", "fire marshal", "waking watch"],
    about: "Keeping people and places safe – shops, offices, building sites, events, pubs and clubs. Most front-line security jobs legally need an SIA licence. The training is short (days, not months), and there is a lot of work in East Kent, especially retail security, events and stewarding. Shifts can include nights and weekends.",
    expect: ["Long shifts, including nights and weekends", "Patrols, checks and watching CCTV", "Dealing calmly with difficult people", "Standing outside or at doors for long periods"],
    roles: ["Security officer (guard)", "Door supervisor", "Retail security / store detective", "Event steward", "CCTV operator", "Concierge / reception security"],
    needs: {"experience": "None needed.", "quals": "Most front-line security jobs need an SIA licence. Security guard training takes about 4 days and door supervisor about 6 days, then you apply for the licence (paid separately). Door supervisors also need an emergency first aid certificate. Event stewarding often needs no licence to start.", "card": "SIA licence"},
    steps: [{"t": "Talk to your work coach", "d": "Ask about funded SIA training – ask before paying for a course yourself, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Choose your licence", "d": "Door Supervisor covers the most jobs (pubs, clubs, events and shops). Security Guard is for sites and offices."}, {"t": "Do the training and apply for the licence", "d": "After passing, apply to the SIA online. Allow a few weeks for checks."}, {"t": "Start with stewarding if you like", "d": "Event stewarding gets you experience while you wait."}, {"t": "Grow your career", "d": "Supervisor, CCTV control room, or security management."}],
    links: [["National Careers Service – security officer", "https://nationalcareers.service.gov.uk/job-profiles/security-officer"], ["National Careers Service – door supervisor", "https://nationalcareers.service.gov.uk/job-profiles/door-supervisor"]],
  },
  {
    id: "sport", name: "Sports & Fitness", icon: "🏋️", full: true,
    skills: { fitness: 2, customer: 1, lead: 1, safety: 1 },
    jobwords: ["gym", "fitness", "lifeguard", "sport", "coach", "swim"],
    about: "Helping people get active – gyms, leisure centres, pools, sports clubs and coaching. Many jobs need a recognised qualification such as a Level 2 gym instructor certificate or the National Pool Lifeguard Qualification, but these are short courses. A Leisure Team Member apprenticeship can include lifeguard, gym and first aid qualifications.",
    expect: ["Early mornings, evenings and weekends", "Motivating people of all ages", "Keeping equipment and pools safe", "Being active yourself"],
    roles: ["Leisure centre / gym assistant", "Pool lifeguard", "Gym instructor", "Sports coach", "Swimming teacher", "Personal trainer (with experience)"],
    needs: {"experience": "None for assistant roles. Coaching volunteers are always welcome at clubs.", "quals": "Lifeguards need the NPLQ (you must be 16+ and able to swim 50 metres in under 60 seconds). Gym instructors need a Level 2 certificate; personal trainers a Level 3.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about lifeguard, gym and coaching courses, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Volunteer at a sports club", "d": "Helping coach a youth team or running sessions is great experience."}, {"t": "Get a short qualification", "d": "NPLQ for lifeguarding, Level 2 Gym Instructor, or a sport's first coaching badge."}, {"t": "Apply for leisure centre roles", "d": "Many leisure centres offer apprenticeships with qualifications included."}, {"t": "Grow your career", "d": "Personal trainer, swimming teacher, duty manager or sports development."}],
    links: [["National Careers Service – fitness instructor", "https://nationalcareers.service.gov.uk/job-profiles/fitness-instructor"], ["National Careers Service – lifeguard", "https://nationalcareers.service.gov.uk/job-profiles/lifeguard"], ["National Careers Service – sports coach", "https://nationalcareers.service.gov.uk/job-profiles/sports-coach"], ["Find an apprenticeship – leisure and sport", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=leisure&location=Margate&distance=30"]],
  },
  {
    id: "voluntary", name: "Voluntary & Charity", icon: "💚", full: true,
    skills: { volunteer: 2, customer: 1, care: 1, admin: 1 },
    jobwords: ["charity", "volunteer", "fundraising", "fundraiser", "community engagement", "community development"],
    about: "Working for charities and community groups – shops, fundraising, support services, youth work and campaigns. Volunteering is also one of the best ways to gain experience for any sector, and it shows employers you are reliable and motivated. Many charities also have paid roles, from shop staff to support workers.",
    expect: ["Working towards a cause you care about", "Small teams and lots of variety", "Some evening and weekend events", "Lots of contact with the public"],
    roles: ["Charity shop assistant or manager", "Fundraising assistant", "Support worker", "Community or youth worker", "Volunteer coordinator", "Charity admin assistant"],
    needs: {"experience": "None for volunteering. Paid roles usually like some volunteering experience.", "quals": "None for most roles. Work with children or vulnerable adults needs an enhanced DBS check.", "card": ""},
    steps: [{"t": "Talk to your work coach", "d": "Ask about local volunteering – it usually does not affect your benefits, but check with them first, and whether a Sector-based Work Academy (SWAP) or Skills Bootcamp is running locally. They may also help with costs through the Flexible Support Fund."}, {"t": "Pick a cause you care about", "d": "Animals, health, young people, the environment or your local community."}, {"t": "Volunteer regularly", "d": "Even a few hours a week builds skills, confidence and a reference."}, {"t": "Apply for paid charity roles", "d": "Charity shop, support worker and fundraising jobs often prefer volunteers."}, {"t": "Grow your career", "d": "Coordinator, project worker or manager in the charity sector."}],
    links: [["National Careers Service – charity fundraiser", "https://nationalcareers.service.gov.uk/job-profiles/charity-fundraiser"], ["National Careers Service – community development worker", "https://nationalcareers.service.gov.uk/job-profiles/community-development-worker"], ["National Careers Service – youth worker", "https://nationalcareers.service.gov.uk/job-profiles/youth-worker"]],
  },
  {
    id: "warehouse", name: "Warehouse", icon: "📦", full: true,
    skills: { stock: 2, manual: 2, reliable: 2, safety: 1, machines: 1, team: 1, computer: 1 },
    jobwords: ["warehouse", "picker", "packer", "picking", "packing", "stock", "goods in", "distribution", "forklift", "reach truck", "flt", "replenish", "night fill", "despatch", "dispatch", "warehouse operative"],
    about: "Receiving, storing, picking, packing and sending out goods for shops, online orders and factories. It is one of the quickest sectors to get into: most jobs need no experience, training is done on the first days, and there is a lot of temp work before Christmas that often turns permanent. Shifts can be days, nights or weekends, and night shifts usually pay more.",
    expect: ["On your feet all shift, lifting and walking a lot", "Handheld scanners and pick targets", "Shift work: earlies, lates, nights, weekends", "Safety boots and hi-vis, often provided"],
    roles: ["Warehouse operative", "Picker / packer", "Goods in / despatch", "Night-fill / replenishment (supermarkets)", "Forklift driver (after training)", "Team leader (after experience)"],
    needs: {
      experience: "None for most operative, picking and packing jobs.",
      quals: "Nothing to start. A forklift licence (counterbalance or reach) opens up better-paid jobs. Novice courses take 3–5 days.",
      card: "Forklift licence (for driver roles only)",
    },
    gaps: { stock: "Learnt in your first days. Supermarket night-fill and Christmas temp jobs are a quick way in.", machines: "Only needed for forklift jobs. A novice counterbalance course is 3–5 days. Ask your work coach before paying yourself." },
    steps: [
      { t: "Ask your work coach about a warehouse or logistics SWAP", d: "Up to 6 weeks of pre-employment training, a placement and a guaranteed interview, while you stay on benefits. Some include forklift training." },
      { t: "Apply for operative, picker and packer jobs", d: "No experience needed. Temp and agency work in the run-up to Christmas often turns permanent." },
      { t: "Show you are reliable", d: "Warehouses care most about turning up on time for every shift. Put your attendance and any shift work on your CV." },
      { t: "Get a forklift licence", d: "Once you are in, many employers train you. If not, a novice counterbalance course is 3–5 days. Check funding with your work coach first." },
      { t: "Move up", d: "Forklift driver, goods-in controller, then team leader. Logistics apprenticeships are also an option." },
    ],
    links: [
      ["Find an apprenticeship – warehouse & logistics", "https://www.findapprenticeship.service.gov.uk/apprenticeships?searchTerm=warehouse&location=Margate&distance=30"],
      ["National Careers Service – warehouse operative", "https://nationalcareers.service.gov.uk/job-profiles/warehouse-worker"],
      ["Kent Adult Education – courses", "https://www.kentadulteducation.co.uk/"],
    ],
  },
];

// When a job title alone doesn't say the type of work (e.g. "Team Member"), the employer decides.
PATHWAY.EMPLOYER_SECTOR = {
  "hospitality": ["greene king", "shepherd neame", "caterlink", "kfc", "mcdonald", "wetherspoon", "harvester", "toby carvery", "mitchells & butlers", "whitbread", "premier inn", "beefeater", "brewers fayre",
    "costa", "greggs", "pizzaexpress", "pizza express", "zizzi", "shepherd neame", "burger king", "nando", "five guys", "wagamama", "pret", "caffè nero", "caffe nero", "starbucks", "travelodge", "hollywood bowl"],
  "retail": ["co-op", "coop", "tesco", "sainsbury", "asda", "morrisons", "lidl", "aldi", "m&s", "marks & spencer", "waitrose", "iceland", "b&m", "boots", "primark", "next", "tk maxx",
    "homesense", "the range", "halfords", "currys", "jd sports", "smyths", "hobbycraft", "hotel chocolat", "specsavers", "poundland", "home bargains", "whsmith", "card factory"],
  "public-sector": ["county council", "district council", "city council", "borough council", "dwp", "hmrc", "kent police"],
  "health-care": ["healthcare", "homecare", "health care", "nhs", "hospitals", "health nhs", "medical centre", "surgery", "home instead", "barchester", "care uk", "hc-one", "bupa", "avery", "hallmark", "bluebird care", "caremark", "helping hands", "right at home", "hcrg"],
  "education": ["school", "academy", "college", "university"],
  "warehouse": ["royal mail", "dpd", "evri", "yodel", "dhl", "amazon"],
  "facilities": ["ocs", "compass group", "sodexo", "iss ", "2gether"],
};

PATHWAY.FUNDING = [
  { t: "Sector-based Work Academy (SWAP)", d: "Up to 6 weeks: training, a work placement and a guaranteed job interview. You stay on your benefits. Ask your work coach what is running locally." },
  { t: "Skills Bootcamps", d: "Free courses of up to 16 weeks for adults 19+, with a job interview at the end. Kent has run them in construction, care, retail, agri-food and creative." },
  { t: "Flexible Support Fund", d: "Your work coach may be able to help with costs like travel to interviews, work clothes or safety boots." },
];

// Where to look when a sector has few local jobs online today (checked Nov 2026)
window.PATHWAY.WHERE = {
 "agriculture": [
  [
   "Pro-Force",
   "https://www.pro-force.co.uk/",
   "the agency that hires for Thanet Earth's glasshouses and packhouse in Birchington"
  ],
  [
   "Thanet Earth",
   "https://www.thanetearth.com/work-with-us",
   "one of East Kent's biggest employers"
  ]
 ],
 "animal-care": [
  [
   "Wildwood Trust",
   "https://employmenthero.com/uk/jobs/organisations/bmbwdhf478/",
   "wildlife park at Herne Common, near Herne Bay"
  ],
  [
   "Howletts & Port Lympne",
   "https://biaza.org.uk/jobs",
   "keeper and park jobs are listed on the BIAZA zoo jobs board"
  ],
  [
   "Pets at Home, Groom Room & Vets4Pets",
   "https://www.petsathomejobs.com/",
   "store, dog grooming and vet nurse jobs, including trainee groomers"
  ]
 ],
 "armed-forces": [
  [
   "British Army",
   "https://jobs.army.mod.uk/",
   ""
  ],
  [
   "Royal Navy",
   "https://www.royalnavy.mod.uk/careers",
   ""
  ],
  [
   "Royal Air Force",
   "https://recruitment.raf.mod.uk/",
   ""
  ]
 ],
 "arts-media": [
  [
   "Turner Contemporary",
   "https://turnercontemporary.org/people-policies/jobs-opportunities",
   "gallery in Margate"
  ],
  [
   "The Marlowe",
   "https://marlowetheatre.com/",
   "theatre in Canterbury – front of house, bar and technical jobs"
  ],
  [
   "Arts Jobs",
   "https://www.artsjobs.org.uk/",
   "the Arts Council's jobs board"
  ]
 ],
 "beauty": [
  [
   "Regis salons",
   "https://regissalons.co.uk/pages/job-listing",
   "including Regis at Fenwick, Canterbury"
  ],
  [
   "TONI&GUY",
   "https://toniandguy.com/careers/job-roles",
   "salon in Canterbury; takes hairdressing apprentices"
  ],
  [
   "Find an apprenticeship",
   "https://www.findapprenticeship.service.gov.uk/",
   "hair and beauty apprenticeships – train while you earn"
  ]
 ],
 "passenger-transport": [
  [
   "Stagecoach South East",
   "https://www.stagecoachbus.com/careers/job-search-results/south-east/all",
   "Thanet, Herne Bay and Dover depots – trainee bus drivers are paid while they train"
  ],
  [
   "Southeastern",
   "https://jobs.southeasternrailway.co.uk/",
   "station staff, conductors and trainee train drivers"
  ]
 ],
 "sport": [
  [
   "Your Leisure",
   "https://yourleisure.uk.com/",
   "runs the Margate, Hartsdown and Ramsgate leisure centres – leisure assistants and lifeguards"
  ],
  [
   "PureGym",
   "https://careers.puregym.com/",
   "gyms in Canterbury"
  ]
 ],
 "security": [
  [
   "Securitas UK",
   "https://jobs.smartrecruiters.com/securitas",
   ""
  ],
  [
   "Security Industry Authority",
   "https://www.gov.uk/government/organisations/security-industry-authority",
   "most security jobs need an SIA licence – find out how to get one"
  ]
 ]
};
