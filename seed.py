"""Sample data so the app looks alive the first time it runs.
Run with: flask --app app seed
"""
from extensions import db
from models import (
    User, Skill, UserSkill, Connection, Project, ProjectRole,
    Team, TeamOpenRole, TeamApplication, Hackathon, Showcase, ShowcaseLike,
)

DEVS = [
    dict(name="Aanya Kapoor", email="aanya@example.com", role="Frontend Developer", location="Pune",
         availability="Open to teams", skills=[("React", 88), ("TypeScript", 80), ("Figma", 70), ("Next.js", 75)],
         bio="Design-minded frontend dev. Loves motion, accessibility and clean component APIs.",
         github="aanya-k"),
    dict(name="Rohan Mehta", email="rohan@example.com", role="Backend Engineer", location="Mumbai",
         availability="Hackathons", skills=[("Node.js", 85), ("Flask", 60), ("MongoDB", 78), ("Docker", 72)],
         bio="Builds REST APIs that stay fast under load. Mentors at two student chapters.",
         github="rohan-m"),
    dict(name="Sana Iqbal", email="sana@example.com", role="ML Engineer", location="Hyderabad",
         availability="Open to teams", skills=[("Python", 90), ("Flask", 65), ("TensorFlow", 70)],
         bio="Applied ML for health and education. Two published notebooks, one stubborn model.",
         github="sana-iq"),
    dict(name="Vikram Rao", email="vikram@example.com", role="Full-Stack Developer", location="Chennai",
         availability="Open to teams", skills=[("Python", 82), ("Flask", 84), ("React", 70), ("SQL", 74)],
         bio="Flask generalist. Wins hackathons by cutting scope early and shipping a clean demo.",
         github="vikram-rao"),
    dict(name="Meera Nair", email="meera@example.com", role="UI/UX Designer", location="Kochi",
         availability="Hackathons", skills=[("Figma", 90), ("React", 55), ("Design Systems", 80)],
         bio="Turns messy ideas into clear flows. Comfortable handing off to developers.",
         github="meera-ux"),
    dict(name="Arjun Desai", email="arjun@example.com", role="DevOps Engineer", location="Ahmedabad",
         availability="Busy", skills=[("Docker", 88), ("AWS", 80), ("Python", 60)],
         bio="Keeps deploys boring. CI pipelines, containers and cost dashboards.",
         github="arjun-ops"),
    dict(name="Ishita Bose", email="ishita@example.com", role="Mobile Developer", location="Kolkata",
         availability="Open to teams", skills=[("Flutter", 80), ("Firebase", 70), ("Python", 50)],
         bio="Ships Flutter apps with offline-first sync. Currently exploring Flask APIs for the backend.",
         github="ishita-b"),
    dict(name="Kabir Malhotra", email="kabir@example.com", role="Backend Engineer", location="Delhi",
         availability="Open to teams", skills=[("Flask", 70), ("SQL", 65), ("Python", 75)],
         bio="Learning in public. Strong with auth flows, sessions and rate limiting.",
         github="kabir-m"),
]

PROJECTS = [
    dict(owner_email="aanya@example.com", title="CampusSwap",
         desc="A peer-to-peer marketplace where students trade books, lab kits and cycles inside one campus.",
         stack="Flask, SQLite, Bootstrap", roles=["Backend Engineer", "UI/UX Designer"]),
    dict(owner_email="sana@example.com", title="StudyBuddy AI",
         desc="Builds a weekly revision plan from a student's syllabus and recommends study partners.",
         stack="Python, Flask, scikit-learn", roles=["Frontend Developer"]),
]

TEAMS = [
    dict(owner_email="vikram@example.com", name="Team Nimbus", goal="Smart India Hackathon 2026",
         members=["vikram@example.com", "rohan@example.com"],
         open_roles=["UI/UX Designer", "ML Engineer"],
         applications=[("meera@example.com", "UI/UX Designer", "Designed 3 hackathon winners, can start this week."),
                       ("sana@example.com", "ML Engineer", "I have a classifier ready for your dataset.")]),
]

HACKS = [
    dict(name="Smart India Hackathon", organizer="Govt. of India", event_date="12 Dec 2026", mode="Hybrid",
         prize="Rs 1,00,000", theme="Open innovation", tags="AI, GovTech, Health"),
    dict(name="HackNova 24h", organizer="IIT Bombay", event_date="21 Jan 2027", mode="On-site",
         prize="Rs 75,000", theme="Developer tools", tags="DevTools, Web, Cloud"),
    dict(name="BuildFest", organizer="MLH Student Chapter", event_date="05 Feb 2027", mode="Online",
         prize="$2,000", theme="Climate tech", tags="Climate, Mobile, IoT"),
]

SHOWCASE = [
    dict(owner_email="vikram@example.com", title="PulseBoard",
         desc="Live analytics dashboard for student clubs with role-based access.",
         stack="Flask, Chart.js, SQLite", likers=["aanya@example.com", "sana@example.com"]),
    dict(owner_email="aanya@example.com", title="NoteNest",
         desc="Markdown notes with offline sync and shared folders.",
         stack="React, Flask API", likers=["vikram@example.com"]),
    dict(owner_email="sana@example.com", title="MediScan",
         desc="Reads prescriptions and flags drug interactions in seconds.",
         stack="Python, Flask, TensorFlow", likers=["aanya@example.com", "rohan@example.com", "vikram@example.com"]),
]


def get_or_create_skill(name):
    sk = Skill.query.filter_by(name=name).first()
    if not sk:
        sk = Skill(name=name)
        db.session.add(sk)
        db.session.flush()
    return sk


def run_seed():
    if User.query.first():
        print("Database already has data, skipping seed.")
        return

    by_email = {}
    for d in DEVS:
        u = User(name=d["name"], email=d["email"], role=d["role"], location=d["location"],
                  availability=d["availability"], bio=d["bio"], github=d["github"],
                  linkedin=f"linkedin.com/in/{d['github']}", portfolio=f"{d['github']}.dev")
        u.set_password("password123")
        db.session.add(u)
        db.session.flush()
        for name, level in d["skills"]:
            db.session.add(UserSkill(user_id=u.id, skill_id=get_or_create_skill(name).id, level=level))
        by_email[d["email"]] = u

    db.session.flush()

    # A couple of existing connections so Network isn't empty
    db.session.add(Connection(requester_id=by_email["aanya@example.com"].id,
                               receiver_id=by_email["vikram@example.com"].id, status="accepted"))
    db.session.add(Connection(requester_id=by_email["sana@example.com"].id,
                               receiver_id=by_email["vikram@example.com"].id, status="pending",
                               message="Saw your hackathon project. Want to team up for the health track?"))

    for p in PROJECTS:
        proj = Project(owner_id=by_email[p["owner_email"]].id, title=p["title"],
                        description=p["desc"], stack=p["stack"])
        db.session.add(proj)
        db.session.flush()
        for r in p["roles"]:
            db.session.add(ProjectRole(project_id=proj.id, name=r))

    for t in TEAMS:
        team = Team(owner_id=by_email[t["owner_email"]].id, name=t["name"], goal=t["goal"])
        team.members = [by_email[e] for e in t["members"]]
        db.session.add(team)
        db.session.flush()
        for r in t["open_roles"]:
            db.session.add(TeamOpenRole(team_id=team.id, name=r))
        for email, role, note in t["applications"]:
            db.session.add(TeamApplication(team_id=team.id, role_name=role,
                                            applicant_id=by_email[email].id, note=note))

    for h in HACKS:
        db.session.add(Hackathon(**h))

    for s in SHOWCASE:
        sc = Showcase(owner_id=by_email[s["owner_email"]].id, title=s["title"],
                       description=s["desc"], stack=s["stack"])
        db.session.add(sc)
        db.session.flush()
        for email in s["likers"]:
            db.session.add(ShowcaseLike(showcase_id=sc.id, user_id=by_email[email].id))

    db.session.commit()
    print(f"Seeded {len(DEVS)} developers, {len(PROJECTS)} projects, {len(TEAMS)} teams, "
          f"{len(HACKS)} hackathons, {len(SHOWCASE)} showcase entries.")
    print("Every seeded account's password is: password123")
