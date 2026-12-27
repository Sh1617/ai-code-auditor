from .database import db

class Sponsor(db.Model):
    sponsor_id=db.Column(db.Integer(), primary_key=True)
    username=db.Column(db.String(), nullable=False, unique=True)
    password=db.Column(db.String(), nullable=False)
    industry=db.Column(db.String(), nullable=False)
    company_name=db.Column(db.String(), nullable=False)
    budget=db.Column(db.String(), nullable=False)
    flagged = db.Column(db.Boolean, default=False)
    campaigns=db.relationship("Campaign", backref="sponsor", lazy=True)
    ad_requests = db.relationship('Ad_request', backref='sponsor', lazy=True)
    #campaigns=db.relationship("Campaign", backref="creator")

class Influencer(db.Model):
    influencer_id=db.Column(db.Integer(), primary_key=True)
    username=db.Column(db.String(), nullable=False, unique=True)
    password=db.Column(db.String(), nullable=False)
    category=db.Column(db.String(), nullable=False)
    niche=db.Column(db.String(), nullable=False)
    reach=db.Column(db.String(), nullable=False)
    flagged = db.Column(db.Boolean, default=False)
    ad_requests = db.relationship('Ad_request', backref='influencer', lazy=True)
    

class Campaign(db.Model):
    campaign_id=db.Column(db.Integer(), primary_key=True)
    sponsor_id=db.Column(db.Integer(), db.ForeignKey("sponsor.sponsor_id"))
    name=db.Column(db.String(), nullable=False)
    description=db.Column(db.String())
    start_date=db.Column(db.String(), nullable=False)
    end_date=db.Column(db.String(), nullable=False)
    budget=db.Column(db.String(), nullable=False)    
    visibility=db.Column(db.String(), default="public")
    goals=db.Column(db.String(), nullable=False)
    ad_requests = db.relationship('Ad_request', backref='campaign', lazy=True)



class Ad_request(db.Model):
    id=db.Column(db.Integer(), primary_key=True)
    campaign_id=db.Column(db.Integer(), db.ForeignKey("campaign.campaign_id"))
    influencer_id=db.Column(db.Integer(), db.ForeignKey("influencer.influencer_id"))
    sponsor_id=db.Column(db.Integer(), db.ForeignKey("sponsor.sponsor_id"))
    messages=db.Column(db.String(), nullable=False)
    requirements=db.Column(db.String(), nullable=False)
    payment=db.Column(db.Integer(), nullable=False)
    status=db.Column(db.String(), nullable=False)
    
    