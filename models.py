from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db

AVAILABILITY = ["Open to teams", "Hackathons", "Busy"]


class Skill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(40), unique=True, nullable=False)


class UserSkill(db.Model):
    __tablename__ = "user_skill"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey("skill.id"), nullable=False)
    level = db.Column(db.Integer, default=60)  # 0-100, shown as a strength bar
    skill = db.relationship("Skill")


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(80), default="Full-Stack Developer")
    location = db.Column(db.String(80), default="")
    bio = db.Column(db.Text, default="")
    availability = db.Column(db.String(30), default="Open to teams")
    github = db.Column(db.String(120), default="")
    linkedin = db.Column(db.String(120), default="")
    portfolio = db.Column(db.String(120), default="")
    avatar_data = db.Column(db.LargeBinary)
    avatar_mimetype = db.Column(db.String(40))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    skills = db.relationship("UserSkill", backref="user", cascade="all, delete-orphan")

    def set_password(self, raw):
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw):
        return check_password_hash(self.password_hash, raw)

    def skill_names(self):
        return [us.skill.name for us in self.skills]

    def initials(self):
        parts = self.name.split()
        return "".join(p[0] for p in parts[:2]).upper()


class Connection(db.Model):
    """A connection request from one developer to another."""
    id = db.Column(db.Integer, primary_key=True)
    requester_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    message = db.Column(db.String(255), default="")
    status = db.Column(db.String(20), default="pending")  # pending / accepted / declined
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    requester = db.relationship("User", foreign_keys=[requester_id])
    receiver = db.relationship("User", foreign_keys=[receiver_id])


class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, default="")
    stack = db.Column(db.String(255), default="")  # comma-separated
    status = db.Column(db.String(30), default="Recruiting")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    owner = db.relationship("User")
    roles = db.relationship("ProjectRole", backref="project", cascade="all, delete-orphan")

    def stack_list(self):
        return [s.strip() for s in self.stack.split(",") if s.strip()]

    def all_applications(self):
        return [a for r in self.roles for a in r.applications]


class ProjectRole(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("project.id"), nullable=False)
    name = db.Column(db.String(80), nullable=False)

    applications = db.relationship(
        "ProjectApplication", backref="role", cascade="all, delete-orphan"
    )


class ProjectApplication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    role_id = db.Column(db.Integer, db.ForeignKey("project_role.id"), nullable=False)
    applicant_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    status = db.Column(db.String(20), default="pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    applicant = db.relationship("User")


team_members = db.Table(
    "team_members",
    db.Column("team_id", db.Integer, db.ForeignKey("team.id"), primary_key=True),
    db.Column("user_id", db.Integer, db.ForeignKey("user.id"), primary_key=True),
)


class Team(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    goal = db.Column(db.String(160), default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    owner = db.relationship("User")
    members = db.relationship("User", secondary=team_members, backref="teams")
    open_roles = db.relationship("TeamOpenRole", backref="team", cascade="all, delete-orphan")
    applications = db.relationship(
        "TeamApplication", backref="team", cascade="all, delete-orphan"
    )


class TeamOpenRole(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    team_id = db.Column(db.Integer, db.ForeignKey("team.id"), nullable=False)
    name = db.Column(db.String(80), nullable=False)


class TeamApplication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    team_id = db.Column(db.Integer, db.ForeignKey("team.id"), nullable=False)
    role_name = db.Column(db.String(80), nullable=False)
    applicant_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    note = db.Column(db.String(255), default="")
    status = db.Column(db.String(20), default="pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    applicant = db.relationship("User")


class Hackathon(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    organizer = db.Column(db.String(120), default="")
    event_date = db.Column(db.String(40), default="")
    mode = db.Column(db.String(30), default="Online")
    prize = db.Column(db.String(40), default="")
    theme = db.Column(db.String(80), default="")
    tags = db.Column(db.String(160), default="")

    participants = db.relationship(
        "HackathonParticipant", backref="hackathon", cascade="all, delete-orphan"
    )

    def tag_list(self):
        return [t.strip() for t in self.tags.split(",") if t.strip()]


class HackathonParticipant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hackathon_id = db.Column(db.Integer, db.ForeignKey("hackathon.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    user = db.relationship("User")


class Showcase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, default="")
    stack = db.Column(db.String(255), default="")
    report_url = db.Column(db.String(255), default="")
    live_url = db.Column(db.String(255), default="")
    image_data = db.Column(db.LargeBinary)
    image_mimetype = db.Column(db.String(40))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    owner = db.relationship("User")
    likes = db.relationship("ShowcaseLike", backref="showcase", cascade="all, delete-orphan")

    def stack_list(self):
        return [s.strip() for s in self.stack.split(",") if s.strip()]


class ShowcaseLike(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    showcase_id = db.Column(db.Integer, db.ForeignKey("showcase.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    __table_args__ = (db.UniqueConstraint("showcase_id", "user_id"),)
