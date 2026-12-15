from flask import Blueprint, render_template, redirect, url_for, flash, request, abort, Response
from flask_login import login_required, current_user
from sqlalchemy import or_
from extensions import db
from models import (
    User, Skill, UserSkill, Connection, Project, ProjectRole, ProjectApplication,
    Team, TeamOpenRole, TeamApplication, Hackathon, HackathonParticipant,
    Showcase, ShowcaseLike, AVAILABILITY,
)

main_bp = Blueprint("main", __name__)

ALLOWED_AVATAR_TYPES = {"image/png", "image/jpeg", "image/webp", "image/gif"}


@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("auth.login"))


def connection_between(a_id, b_id):
    return Connection.query.filter(
        or_(
            db.and_(Connection.requester_id == a_id, Connection.receiver_id == b_id),
            db.and_(Connection.requester_id == b_id, Connection.receiver_id == a_id),
        )
    ).first()


@main_bp.route("/dashboard")
@login_required
def dashboard():
    my_connections = Connection.query.filter(
        Connection.status == "accepted",
        or_(Connection.requester_id == current_user.id, Connection.receiver_id == current_user.id),
    ).count()
    pending_incoming = Connection.query.filter_by(
        receiver_id=current_user.id, status="pending"
    ).count()
    my_team_ids = [t.id for t in current_user.teams]
    pending_team_apps = TeamApplication.query.filter(
        TeamApplication.team_id.in_(my_team_ids or [-1]), TeamApplication.status == "pending"
    ).count()
    active_projects = Project.query.filter_by(owner_id=current_user.id).count()

    connected_ids = {current_user.id}
    for c in Connection.query.filter(
        or_(Connection.requester_id == current_user.id, Connection.receiver_id == current_user.id)
    ):
        connected_ids.add(c.requester_id)
        connected_ids.add(c.receiver_id)
    recommended = User.query.filter(
        User.id.notin_(connected_ids), User.availability != "Busy"
    ).limit(3).all()

    upcoming_hacks = Hackathon.query.limit(3).all()

    return render_template(
        "dashboard.html",
        my_connections=my_connections,
        pending_incoming=pending_incoming,
        pending_team_apps=pending_team_apps,
        active_projects=active_projects,
        recommended=recommended,
        upcoming_hacks=upcoming_hacks,
    )


@main_bp.route("/discover")
@login_required
def discover():
    q = request.args.get("q", "").strip()
    role = request.args.get("role", "")
    avail = request.args.get("avail", "")
    selected_skills = request.args.getlist("skill")

    query = User.query.filter(User.id != current_user.id)
    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(User.name.ilike(like), User.role.ilike(like), User.location.ilike(like))
        )
    if role:
        query = query.filter(User.role == role)
    if avail:
        query = query.filter(User.availability == avail)

    results = query.all()
    if selected_skills:
        wanted = set(selected_skills)
        results = [u for u in results if wanted.issubset(set(u.skill_names()))]

    all_roles = [r[0] for r in db.session.query(User.role).distinct()]
    all_skills = [s.name for s in Skill.query.order_by(Skill.name).all()]

    conn_status = {}
    for u in results:
        c = connection_between(current_user.id, u.id)
        conn_status[u.id] = c.status if c else None

    return render_template(
        "discover.html",
        results=results,
        q=q,
        role=role,
        avail=avail,
        selected_skills=selected_skills,
        all_roles=all_roles,
        all_skills=all_skills,
        conn_status=conn_status,
    )


@main_bp.route("/network")
@login_required
def network():
    incoming = Connection.query.filter_by(receiver_id=current_user.id, status="pending").all()
    sent = Connection.query.filter_by(requester_id=current_user.id, status="pending").all()
    accepted = Connection.query.filter(
        Connection.status == "accepted",
        or_(Connection.requester_id == current_user.id, Connection.receiver_id == current_user.id),
    ).all()
    connections = []
    for c in accepted:
        other = c.receiver if c.requester_id == current_user.id else c.requester
        connections.append(other)
    return render_template("network.html", incoming=incoming, sent=sent, connections=connections)


@main_bp.route("/network/connect/<int:user_id>", methods=["POST"])
@login_required
def connect(user_id):
    if user_id == current_user.id:
        abort(400)
    target = User.query.get_or_404(user_id)
    existing = connection_between(current_user.id, user_id)
    if existing:
        flash(f"There is already a connection with {target.name}.", "info")
    else:
        db.session.add(Connection(requester_id=current_user.id, receiver_id=user_id,
                                   message=request.form.get("message", "")))
        db.session.commit()
        flash(f"Request sent to {target.name}.", "success")
    return redirect(request.referrer or url_for("main.discover"))


@main_bp.route("/network/respond/<int:conn_id>/<action>", methods=["POST"])
@login_required
def respond_connection(conn_id, action):
    conn = Connection.query.get_or_404(conn_id)
    if conn.receiver_id != current_user.id:
        abort(403)
    if action == "accept":
        conn.status = "accepted"
        flash(f"You are now connected with {conn.requester.name}.", "success")
    elif action == "decline":
        db.session.delete(conn)
        flash("Request declined.", "info")
    db.session.commit()
    return redirect(url_for("main.network"))


@main_bp.route("/profile")
@main_bp.route("/profile/<int:user_id>")
@login_required
def profile(user_id=None):
    user = current_user if user_id is None else User.query.get_or_404(user_id)
    is_me = user.id == current_user.id
    conn = None if is_me else connection_between(current_user.id, user.id)
    my_projects = Project.query.filter_by(owner_id=user.id).all() if is_me else []
    my_showcase = Showcase.query.filter_by(owner_id=user.id).all()
    return render_template(
        "profile.html", user=user, is_me=is_me, conn=conn,
        my_projects=my_projects, my_showcase=my_showcase,
        availability_options=AVAILABILITY,
    )


@main_bp.route("/profile/edit", methods=["POST"])
@login_required
def edit_profile():
    current_user.bio = request.form.get("bio", current_user.bio).strip()
    current_user.role = request.form.get("role", current_user.role).strip() or current_user.role
    current_user.location = request.form.get("location", current_user.location).strip()
    availability = request.form.get("availability", "").strip()
    if availability in AVAILABILITY:
        current_user.availability = availability
    current_user.github = request.form.get("github", current_user.github).strip()
    current_user.linkedin = request.form.get("linkedin", current_user.linkedin).strip()
    current_user.portfolio = request.form.get("portfolio", current_user.portfolio).strip()
    db.session.commit()
    flash("Profile updated.", "success")
    return redirect(url_for("main.profile"))


@main_bp.route("/profile/skill", methods=["POST"])
@login_required
def add_skill():
    name = request.form.get("skill", "").strip()
    level = request.form.get("level", "60")
    if name:
        skill = Skill.query.filter_by(name=name).first()
        if not skill:
            skill = Skill(name=name)
            db.session.add(skill)
            db.session.flush()
        if name not in current_user.skill_names():
            db.session.add(UserSkill(user_id=current_user.id, skill_id=skill.id,
                                      level=int(level) if level.isdigit() else 60))
            db.session.commit()
            flash(f"{name} added to your skills.", "success")
    return redirect(url_for("main.profile"))


@main_bp.route("/profile/avatar", methods=["POST"])
@login_required
def upload_avatar():
    file = request.files.get("avatar")
    if not file or not file.filename:
        flash("Choose an image to upload.", "error")
        return redirect(url_for("main.profile"))
    if file.mimetype not in ALLOWED_AVATAR_TYPES:
        flash("Please upload a PNG, JPEG, WEBP or GIF image.", "error")
        return redirect(url_for("main.profile"))
    current_user.avatar_data = file.read()
    current_user.avatar_mimetype = file.mimetype
    db.session.commit()
    flash("Profile picture updated.", "success")
    return redirect(url_for("main.profile"))


@main_bp.route("/profile/avatar/remove", methods=["POST"])
@login_required
def remove_avatar():
    current_user.avatar_data = None
    current_user.avatar_mimetype = None
    db.session.commit()
    flash("Profile picture removed.", "success")
    return redirect(url_for("main.profile"))


@main_bp.route("/profile/avatar/<int:user_id>")
@login_required
def avatar_image(user_id):
    user = User.query.get_or_404(user_id)
    if not user.avatar_data:
        abort(404)
    return Response(user.avatar_data, mimetype=user.avatar_mimetype)


# ---------- Projects ----------

@main_bp.route("/projects")
@login_required
def projects():
    all_projects = Project.query.order_by(Project.created_at.desc()).all()
    applied_role_ids = {
        a.role_id for a in ProjectApplication.query.filter_by(applicant_id=current_user.id)
    }
    return render_template("projects.html", projects=all_projects, applied_role_ids=applied_role_ids)


@main_bp.route("/projects/new", methods=["POST"])
@login_required
def new_project():
    title = request.form.get("title", "").strip()
    desc = request.form.get("description", "").strip()
    stack = request.form.get("stack", "").strip()
    roles = [r.strip() for r in request.form.get("roles", "").split(",") if r.strip()]
    if not title or not desc or not roles:
        flash("A project needs a title, a description and at least one role.", "error")
        return redirect(url_for("main.projects"))
    proj = Project(owner_id=current_user.id, title=title, description=desc, stack=stack)
    db.session.add(proj)
    db.session.flush()
    for r in roles:
        db.session.add(ProjectRole(project_id=proj.id, name=r))
    db.session.commit()
    flash("Project published.", "success")
    return redirect(url_for("main.projects"))


@main_bp.route("/projects/apply/<int:role_id>", methods=["POST"])
@login_required
def apply_project_role(role_id):
    role = ProjectRole.query.get_or_404(role_id)
    if role.project.owner_id == current_user.id:
        flash("You can't apply to your own project.", "error")
        return redirect(url_for("main.projects"))
    exists = ProjectApplication.query.filter_by(role_id=role_id, applicant_id=current_user.id).first()
    if not exists:
        db.session.add(ProjectApplication(role_id=role_id, applicant_id=current_user.id))
        db.session.commit()
        flash(f"Application sent for {role.name}.", "success")
    return redirect(url_for("main.projects"))


@main_bp.route("/projects/application/<int:app_id>/<action>", methods=["POST"])
@login_required
def respond_project_application(app_id, action):
    application = ProjectApplication.query.get_or_404(app_id)
    if application.role.project.owner_id != current_user.id:
        abort(403)
    if action == "accept":
        application.status = "accepted"
        flash(f"{application.applicant.name} accepted for {application.role.name}.", "success")
    elif action == "reject":
        application.status = "rejected"
        flash("Application rejected.", "info")
    db.session.commit()
    return redirect(url_for("main.projects"))


# ---------- Teams ----------

@main_bp.route("/teams")
@login_required
def teams():
    all_teams = Team.query.order_by(Team.created_at.desc()).all()
    all_users = User.query.filter(User.id != current_user.id).order_by(User.name).all()
    applied_role_names = {
        a.team_id: a.role_name
        for a in TeamApplication.query.filter_by(applicant_id=current_user.id)
    }
    return render_template(
        "teams.html", teams=all_teams, all_users=all_users,
        applied_role_names=applied_role_names,
    )


@main_bp.route("/teams/new", methods=["POST"])
@login_required
def new_team():
    name = request.form.get("name", "").strip()
    goal = request.form.get("goal", "").strip()
    roles = [r.strip() for r in request.form.get("roles", "").split(",") if r.strip()]
    if not name:
        flash("A team needs a name.", "error")
        return redirect(url_for("main.teams"))
    team = Team(owner_id=current_user.id, name=name, goal=goal)
    team.members.append(current_user)
    db.session.add(team)
    db.session.flush()
    for r in roles:
        db.session.add(TeamOpenRole(team_id=team.id, name=r))
    db.session.commit()
    flash("Team created.", "success")
    return redirect(url_for("main.teams"))


@main_bp.route("/teams/<int:team_id>/invite", methods=["POST"])
@login_required
def invite_to_team(team_id):
    team = Team.query.get_or_404(team_id)
    if team.owner_id != current_user.id:
        abort(403)
    user_id = request.form.get("user_id", type=int)
    role_id = request.form.get("role_id", type=int)
    user = User.query.get_or_404(user_id)
    if user not in team.members:
        team.members.append(user)
        role = TeamOpenRole.query.get(role_id)
        if role and role.team_id == team.id:
            db.session.delete(role)
        db.session.commit()
        flash(f"{user.name} joined {team.name}.", "success")
    return redirect(url_for("main.teams"))


@main_bp.route("/teams/<int:team_id>/apply", methods=["POST"])
@login_required
def apply_to_team(team_id):
    team = Team.query.get_or_404(team_id)
    role_name = request.form.get("role_name", "").strip()
    note = request.form.get("note", "").strip()
    if role_name:
        db.session.add(TeamApplication(team_id=team.id, role_name=role_name,
                                        applicant_id=current_user.id, note=note))
        db.session.commit()
        flash(f"Application sent to {team.name}.", "success")
    return redirect(url_for("main.teams"))


@main_bp.route("/teams/application/<int:app_id>/<action>", methods=["POST"])
@login_required
def respond_team_application(app_id, action):
    application = TeamApplication.query.get_or_404(app_id)
    team = application.team
    if team.owner_id != current_user.id:
        abort(403)
    if action == "accept":
        application.status = "accepted"
        if application.applicant not in team.members:
            team.members.append(application.applicant)
        role = TeamOpenRole.query.filter_by(team_id=team.id, name=application.role_name).first()
        if role:
            db.session.delete(role)
        flash(f"{application.applicant.name} added to {team.name}.", "success")
    elif action == "reject":
        application.status = "rejected"
        flash("Application rejected.", "info")
    db.session.commit()
    return redirect(url_for("main.teams"))


# ---------- Hackathons ----------

@main_bp.route("/hackathons")
@login_required
def hackathons():
    all_hacks = Hackathon.query.all()
    joined_ids = {
        p.hackathon_id for p in HackathonParticipant.query.filter_by(user_id=current_user.id)
    }
    participants = {}
    for h in all_hacks:
        participants[h.id] = [p.user for p in h.participants]
    return render_template("hackathons.html", hacks=all_hacks, joined_ids=joined_ids,
                            participants=participants)


@main_bp.route("/hackathons/new", methods=["POST"])
@login_required
def new_hackathon():
    name = request.form.get("name", "").strip()
    organizer = request.form.get("organizer", "").strip()
    event_date = request.form.get("event_date", "").strip()
    mode = request.form.get("mode", "Online").strip()
    prize = request.form.get("prize", "").strip()
    theme = request.form.get("theme", "").strip()
    tags = request.form.get("tags", "").strip()
    if not name:
        flash("A hackathon needs a name.", "error")
        return redirect(url_for("main.hackathons"))
    db.session.add(Hackathon(
        name=name, organizer=organizer, event_date=event_date,
        mode=mode, prize=prize, theme=theme, tags=tags,
    ))
    db.session.commit()
    flash("Hackathon posted.", "success")
    return redirect(url_for("main.hackathons"))


@main_bp.route("/hackathons/<int:hack_id>/join", methods=["POST"])
@login_required
def join_hackathon(hack_id):
    hack = Hackathon.query.get_or_404(hack_id)
    exists = HackathonParticipant.query.filter_by(hackathon_id=hack_id, user_id=current_user.id).first()
    if not exists:
        db.session.add(HackathonParticipant(hackathon_id=hack_id, user_id=current_user.id))
        db.session.commit()
        flash(f"You are registered for {hack.name}.", "success")
    return redirect(url_for("main.hackathons"))


# ---------- Showcase ----------

@main_bp.route("/showcase")
@login_required
def showcase():
    items = Showcase.query.order_by(Showcase.created_at.desc()).all()
    liked_ids = {
        l.showcase_id for l in ShowcaseLike.query.filter_by(user_id=current_user.id)
    }
    return render_template("showcase.html", items=items, liked_ids=liked_ids)


@main_bp.route("/showcase/new", methods=["POST"])
@login_required
def new_showcase():
    title = request.form.get("title", "").strip()
    desc = request.form.get("description", "").strip()
    stack = request.form.get("stack", "").strip()
    report_url = request.form.get("report_url", "").strip()
    live_url = request.form.get("live_url", "").strip()
    if not title:
        flash("Give your project a title.", "error")
        return redirect(url_for("main.showcase"))
    item = Showcase(
        owner_id=current_user.id, title=title, description=desc, stack=stack,
        report_url=report_url, live_url=live_url,
    )
    image = request.files.get("image")
    if image and image.filename:
        if image.mimetype in ALLOWED_AVATAR_TYPES:
            item.image_data = image.read()
            item.image_mimetype = image.mimetype
        else:
            flash("Project picture must be a PNG, JPEG, WEBP or GIF image.", "error")
            return redirect(url_for("main.showcase"))
    db.session.add(item)
    db.session.commit()
    flash("Project added to the showcase.", "success")
    return redirect(url_for("main.showcase"))


@main_bp.route("/showcase/<int:item_id>/like", methods=["POST"])
@login_required
def like_showcase(item_id):
    item = Showcase.query.get_or_404(item_id)
    existing = ShowcaseLike.query.filter_by(showcase_id=item.id, user_id=current_user.id).first()
    if existing:
        db.session.delete(existing)
    else:
        db.session.add(ShowcaseLike(showcase_id=item.id, user_id=current_user.id))
    db.session.commit()
    return redirect(url_for("main.showcase"))


@main_bp.route("/showcase/<int:item_id>/image")
@login_required
def showcase_image(item_id):
    item = Showcase.query.get_or_404(item_id)
    if not item.image_data:
        abort(404)
    return Response(item.image_data, mimetype=item.image_mimetype)
