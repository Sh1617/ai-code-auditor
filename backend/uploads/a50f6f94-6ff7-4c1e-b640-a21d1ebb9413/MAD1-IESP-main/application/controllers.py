from flask import Flask, render_template, redirect, request, url_for,session
from flask import current_app as app
from .models import *
import datetime
from flask_login import LoginManager
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg") #tkAgg


login_manager = LoginManager()
login_manager.init_app(app)


# manager
@login_manager.user_loader
def load_user(user_id):
    return Sponsor.query.get(int(user_id)) or Influencer.query.get(int(user_id))


#Home page
@app.route('/')
def home():
    return render_template("home.html")

#user login
@app.route('/userlogin', methods=['GET','POST'])
def user_login():
    if request.method=='POST':
        u_name=request.form.get("u_name")
        pwd=request.form.get("pwd")
        this_sponsor=Sponsor.query.filter_by(username=u_name).first()
        this_influencer=Influencer.query.filter_by(username=u_name).first()
        if this_sponsor and this_sponsor.password == pwd:
            if this_sponsor.flagged:
                return "This sponsor account is blocked."
            
            return redirect(url_for('sponsor_dash', id=this_sponsor.sponsor_id))
        elif this_influencer and this_influencer.password == pwd:
            if this_influencer.flagged:
                return "This influencer account is blocked."
            return redirect(url_for('influencer_profile', id=this_influencer.influencer_id)) 
        else:
            return "Invalid username or password"
            
    return render_template('login.html')


#sponsor register
@app.route('/sponsor_reg', methods=['GET','POST'])
def user_sponsor_reg():
    if request.method=='POST':
        u_name=request.form.get("u_name")
        pwd=request.form.get("pwd")
        industry=request.form.get("industry")
        company_name=request.form.get("company_name")
        budget=request.form.get("budget")
        this_user=Sponsor.query.filter_by(username=u_name).first() 
        if this_user:
            return "user already exists"
        else: 
            new_user=Sponsor(username=u_name,password=pwd,industry=industry,company_name=company_name,budget=budget)
            db.session.add(new_user)
            db.session.commit()
            return redirect('/userlogin')
    return render_template('sponsor_reg.html')




#Sponsor profile
@app.route('/sponsor_profile', methods=['GET'])
def sponsor_dash():

    sponsor_id = request.args.get('id')
    if not sponsor_id:
        return "Sponsor ID is required", 400
    
    user=Sponsor.query.filter_by(sponsor_id = sponsor_id).first()
    if not user:
        return "Sponsor not found", 404
    
    requestsA = Ad_request.query.join(Campaign).filter(Campaign.sponsor_id == sponsor_id,Ad_request.status == 'Accepted').all()
    
    requests = Ad_request.query.join(Campaign).filter(
        Campaign.sponsor_id == sponsor_id,
        Ad_request.status != 'Accepted'     
    ).all()  
    
    sent_requests = Ad_request.query.filter_by(sponsor_id=sponsor_id).all()
    print(requestsA)                                                                             
    print(requests)                                                                     
    return render_template('sponsor_profile.html',sponsor_id=sponsor_id,user=user,requests=requests,requestsA=requestsA,sent_requests=sent_requests)   


#upadte send request by sponsor
@app.route('/edit_request_spon/<int:id>', methods=['GET', 'POST'])
def edit_request_spon(id):
    ad_request = Ad_request.query.get(id)
    print(ad_request)
    if not ad_request:
        return "Request ID is required", 400   
    
    if request.method == 'POST':        
        ad_request.messages = request.form['messages']
        ad_request.requirements = request.form['requirements']
        ad_request.payment = request.form['payment']
        db.session.commit()
        return redirect(f'/sponsor_profile?id={ad_request.sponsor_id}')
    return render_template('edit_request_influencer.html', ad_request=ad_request)


#delete request send by sponsor 
@app.route('/delete_request_spon/<int:id>', methods=['POST'])
def delete_request_spon(id):
    ad_request = Ad_request.query.get(id)
    if not ad_request:
        return "Request not found", 404
    db.session.delete(ad_request)
    db.session.commit()
    return redirect(f'/sponsor_profile?id={ad_request.sponsor_id}')



#Sponsor camp
@app.route('/sponsor_camp', methods=['GET','POST'])
def sponsor_camp():
    sponsor_id = request.args.get('id')
    if not sponsor_id:
        return "Sponsor ID is required", 400
    user=Sponsor.query.filter_by(sponsor_id = sponsor_id).first()
    if not user:
        return "Sponsor not found", 404
    campaigns = Campaign.query.filter_by(sponsor_id=sponsor_id).all()

    unique_campaigns = {}
    for campaign in campaigns:
        if campaign.name not in unique_campaigns:
            unique_campaigns[campaign.name] = campaign
    
    unique_campaigns_list = list(unique_campaigns.values())
    return render_template('sponsor_camp.html',user=user,campaigns=unique_campaigns_list)


# Delete campaign
@app.route('/delete_campaign', methods=['POST'])
def delete_campaign():
    campaign_id = request.form.get('campaign_id')
    print(f"Received campaign_id: {campaign_id}") 
    if not campaign_id:
        return "Campaign ID is required", 400
    
    campaign = Campaign.query.get(campaign_id)
    if not campaign:
        return "Campaign not found", 404
    
    db.session.delete(campaign)
    try:
        
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return str(e)
    
    return redirect(f'/sponsor_camp?id={campaign.sponsor_id}')
    

#Edit Campaign
@app.route('/edit_campaign', methods=['GET', 'POST'])
def edit_campaign():
    campaign_id = request.args.get('campaign_id')
    if not campaign_id:
        return "Campaign ID is required", 400
    
    campaign = Campaign.query.filter_by(campaign_id=campaign_id).first()
    if not campaign:
        return "Campaign not found", 404
    
    if request.method == 'POST':
        campaign.name = request.form['name']
        campaign.start_date = request.form['start_date']
        campaign.end_date = request.form['end_date']
        campaign.budget = request.form['budget']
        campaign.description = request.form['description']
        campaign.visibility = request.form['visibility']
        campaign.goals = request.form['goals']
        
        db.session.commit()
        return redirect(url_for('sponsor_camp', id=campaign.sponsor_id))
    
    return render_template('edit_campaign.html', campaign=campaign)


#sponsor find Influencer
@app.route('/sponsor_find', methods=['GET'])
def sponsor_find():
    sponsor_id = request.args.get('id')
    if not sponsor_id:
        return "Sponsor ID is required", 400
    
    user=Sponsor.query.filter_by(sponsor_id = sponsor_id).first()
    if not user:
        return "Sponsor not found", 404
    
    search_query = request.args.get('search')
    niche = request.args.get('niche')
    reach_min = request.args.get('reach_min')
    reach_max = request.args.get('reach_max')
    
    influencer_query = Influencer.query

    if search_query:
        influencer_query = influencer_query.filter(Influencer.username.ilike(f'%{search_query}%'))

    if niche:
        influencer_query = influencer_query.filter(Influencer.niche.ilike(f'%{niche}%'))

    if reach_min:
        try:
            reach_min_value = int(reach_min)
            influencer_query = influencer_query.filter(Influencer.reach >= reach_min_value)
        except ValueError:
            pass

    if reach_max:
        try:
            reach_max_value = int(reach_max)
            influencer_query = influencer_query.filter(Influencer.reach <= reach_max_value)
        except ValueError:
            pass
    
    influencers = influencer_query.all()
    for influencer in influencers:
        print(f"Influencer: {influencer.username}, ID: {influencer.influencer_id}")
    campaigns = Campaign.query.filter_by(sponsor_id=sponsor_id).all()
    return render_template('sponsor_find.html', user=user, influencers=influencers, campaigns=campaigns)



#view
@app.route('/viewReq/<int:id>',methods=['GET'])
def viewReq(id):
    requests=Ad_request.query.get(id)
    return render_template('viewReq.html',requests=requests)

#Accept
@app.route('/Acept/<int:id>',methods=['POST'])
def Acept(id):
    requests=Ad_request.query.get(id)
    requests.status="Accepted"
    db.session.commit()
    return redirect(url_for('sponsor_dash',id=requests.campaign.sponsor_id))
          

#Reject
@app.route('/Reject/<int:id>',methods=['POST'])
def Reject(id):
    requests=Ad_request.query.get(id)
    requests.status="Rejected"
    db.session.commit()
    return redirect(url_for('sponsor_dash', id=requests.campaign.sponsor_id))


#Influencer Details

@app.route('/influencer_details/<int:id>')
def influencer_details(id):
    influencer = Influencer.query.get(id)  
    if not influencer:
        return "Influencer not found", 404
    user_id = request.args.get('user_id')
    user = Sponsor.query.get(user_id)
    if not user:
        return "Sponsor not found", 404
    return render_template('influencer_details.html', user=user, influencer=influencer)



#influencer register
@app.route('/influencer_reg', methods=['GET','POST'])
def user_influencer_reg():
    if request.method=='POST':
        u_name=request.form.get("u_name")
        pwd=request.form.get("pwd")
        category=request.form.get("category")
        niche=request.form.get("niche")
        reach=request.form.get("reach")
        flagged=False
        this_user=Influencer.query.filter_by(username=u_name).first() 
        if this_user:
            return "user already exists"
        else:
            new_user=Influencer(username=u_name,password=pwd,category=category,niche=niche,reach=reach,flagged=flagged)
            db.session.add(new_user)
            db.session.commit()
            return redirect('/userlogin')
    return render_template('influencer_reg.html')

#user profile
@app.route('/user/<int:user_id>', methods=['GET', 'POST'])
def user(user_id):
    user = Sponsor.query.get(user_id) or Influencer.query.get(user_id)
    if not user:
        return "User not found", 404
    campaigns = Campaign.query.filter_by(sponsor_id=user_id).all()
    return render_template('sponsor_profile.html', user=user, campaigns=campaigns)


#Campaigns create
@app.route('/campaigns_create', methods=['GET','POST'])
def campaigns_create():
    user_id = request.args.get('user_id')
    if not user_id:
        return "User ID is required", 400
    user = Sponsor.query.get(user_id)
    if not user:
        return "Sponsor not found", 404
    
    if request.method=='POST':
        name=request.form.get('name')
        existing_campaign = Campaign.query.filter_by(name=name, sponsor_id=user_id).first()
        if existing_campaign:
            error_message = "This campaign is already created."
            return render_template('create_campaign.html', user=user, error_message=error_message)

        start_date=request.form.get('start_date')
        end_date=request.form.get('end_date')
        budget=request.form.get('budget')
        description=request.form.get('description')
        visibility=request.form.get('visibility')
        goals=request.form.get('goals')
        
        new_campaign=Campaign(name=name, start_date=start_date, end_date=end_date, budget=budget, description=description, visibility=visibility, goals=goals,sponsor_id=user_id)
        db.session.add(new_campaign)
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            return str(e)
        return redirect(url_for('sponsor_camp', id=user_id))
          
    return render_template('create_campaign.html',user=user)




#Influencer profile
@app.route('/influencer_profile', methods=['GET'])
def influencer_profile():
    influencer_id = request.args.get('id')
    if not influencer_id:
        return "Influencer ID is required", 400
    user=Influencer.query.filter_by(influencer_id = influencer_id).first()
    if not user:
        return "Influencer not found", 404
    ad_requests = Ad_request.query.filter_by(influencer_id=influencer_id).filter(Ad_request.sponsor_id.isnot(None)).all()
    active_requests = [req for req in ad_requests if req.status == "Accepted"] 
    new_requests = [req for req in ad_requests if req.status == "Pending"]  
    sent_requests= Ad_request.query.filter_by(influencer_id=influencer_id).all()
    
    return render_template('influencer_dash.html',user=user, requests=ad_requests,new_requests=new_requests, active_requests=active_requests,sent_requests=sent_requests)


#Accepted by influencer
@app.route('/Acept_in_inf/<int:id>',methods=['POST'])
def Acept_in_inf(id):
    ad_request=Ad_request.query.get(id)
    if ad_request:
        ad_request.status="Accepted"
        db.session.commit()
    return redirect(url_for('influencer_profile',id=ad_request.influencer_id))
           

#Reject by influencer
@app.route('/Reject_in_inf/<int:id>',methods=['POST'])
def Reject_in_inf(id):
    ad_request = Ad_request.query.get(id)
    if ad_request:
        ad_request.status = "Rejected"
        db.session.commit()
    
    return redirect(url_for('influencer_profile', id=ad_request.influencer_id))
    

#Influencer find
@app.route('/influencer_find', methods=['GET'])
def influencer_find():
    influencer_id = request.args.get('id')
    if not influencer_id:
        return "Influencer ID is required", 400
    
    user=Influencer.query.filter_by(influencer_id = influencer_id).first()
    if not user:
        return "Influencer not found", 404
    
    search_query = request.args.get('search')
    campaign_filter = request.args.get('campaign_id')
    min_budget = request.args.get('min_budget')
    max_budget = request.args.get('max_budget')
    
    query = Campaign.query.filter_by(visibility='Public')
    
    if search_query:
        query = query.filter(Campaign.name.ilike(f'%{search_query}%'))
    
    if campaign_filter:
        query = query.filter_by(campaign_id=campaign_filter)
    
    if min_budget:
        query = query.filter(Campaign.budget >= int(min_budget))
    
    if max_budget:
        query = query.filter(Campaign.budget <= int(max_budget))
    
    campaigns = query.all()
    
    return render_template('influencer_find.html', user=user, campaigns=campaigns)


#campaign Details
@app.route('/camp_details/<int:id>')
def camp_details(id):
    campaign = Campaign.query.get(id)  
    if not campaign:
        return "Campaign not found", 404
    user_id = request.args.get('user_id')
    user = Influencer.query.get(user_id)
    if not user:
        return "influencer not found", 404
    return render_template('camp_details.html', user=user, campaign=campaign)



#Ad Request
@app.route('/ad_request', methods=['GET','POST'])
def ad_request():   
    user_id = request.args.get('user_id')
    campaign_id = request.args.get('campaign_id')
    sponsor_id = request.args.get('sponsor_id')
    if not user_id or not campaign_id or not sponsor_id:
        return "User Id , Campaign ID, and Sponsor ID are required", 400
    user = Influencer.query.get(user_id)
    campaign = Campaign.query.get(campaign_id)
    sponsor = Sponsor.query.get(sponsor_id)
    if not user or not campaign or not sponsor:    
        return "Influencer, Campaign, or Sponsor not found", 404
    
    if request.method=='POST':
        messages=request.form.get('messages')
        requirements=request.form.get('requirements')
        payment=request.form.get('payment')
        status=request.form.get('status')
        influencer_id = request.form.get('influencer_id')
        campaign_id = request.form.get('campaign_id')
        sponsor_id = request.form.get('sponsor_id')
        
        if not messages or not requirements or not payment or not influencer_id or not campaign_id or not sponsor_id :    
            return "Please fill out all fields."
        
        
        existing_request = Ad_request.query.filter_by(
            sponsor_id=sponsor_id,
            influencer_id=influencer_id,
            campaign_id=campaign_id
        ).first()

        if existing_request:
            return "A request for this campaign has already been made to this influencer", 400
        
        new_ad_request=Ad_request(messages=messages, requirements=requirements, payment=payment,status=status, influencer_id=influencer_id, campaign_id=campaign_id, sponsor_id=sponsor_id)
        db.session.add(new_ad_request)
        db.session.commit()
        return redirect(f'/user/{user.influencer_id}')
    return render_template('ad_request.html', user_id=user_id, user=user, influencers=Influencer.query.all(), campaigns=Campaign.query.all(), sponsor_id=sponsor_id)
        


#inf_req
@app.route('/inf_req', methods=['GET','POST'])
def inf_req():
    user_id = request.args.get('user_id')
    campaign_id = request.args.get('id')   
    if request.method == 'POST':
        campaign_id = request.args.get('campaign_id')  
        if not campaign_id:                            
            return "Campaign ID is required", 400     

        user = Influencer.query.get(user_id)         
        campaign=Campaign.query.get(campaign_id)     
        if not user:                                 
            return "Influencer not found", 404       
        if not campaign:                             
            return "Campaign not found", 404            
    
        messages=request.form.get('messages')
        requirements=request.form.get('requirements')
        payment=request.form.get('payment')
        
        if not messages or not requirements or not payment:
            return "Please fill out all fields.", 400
        
        existing_request = Ad_request.query.filter_by(
            influencer_id=user_id,
            campaign_id=campaign_id
        ).first()
        if existing_request:
            return "A request for this campaign has already been made to this influencer", 400
        new_inf_req=Ad_request(messages=messages,requirements=requirements,payment=payment,campaign_id=campaign_id,influencer_id=user_id,status='Pending')
        db.session.add(new_inf_req)
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            return str(e)
        return redirect(url_for('influencer_find', id=user_id))
        
    if not user_id:
        return "User ID is required", 400

    user = Influencer.query.get(user_id)
    if not user:
        return "Influencer not found", 404
     
    campaigns =Campaign.query.get(campaign_id)  
    return render_template('inf_req.html',user=user,campaigns=campaigns)


#edit a request send by influencer
@app.route('/edit_request_inf/<int:id>', methods=['GET', 'POST'])
def edit_request_inf(id):
    ad_request = Ad_request.query.get(id)
    if not ad_request:
        return "Request not found", 404

    if request.method == 'POST':
        ad_request.messages = request.form.get('messages')
        ad_request.requirements = request.form.get('requirements')
        ad_request.payment = request.form.get('payment')
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            return str(e)
        return redirect(f'/influencer_profile?id={ad_request.influencer_id}')
    
    return render_template('edit_request_influencer.html', ad_request=ad_request)



#delete request send by influencer
@app.route('/delete_request_inf/<int:id>', methods=['POST'])
def delete_request_inf(id):
    request = Ad_request.query.get(id)
    if not request:
        return "Request not found", 404

    influencer_id = request.influencer_id
    try:
        db.session.delete(request)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return str(e)
    return redirect(f'/influencer_profile?id={influencer_id}')



#sponsor_req
@app.route('/spon_req', methods=['GET','POST'])
def spon_req():
    user_id = request.args.get('user_id')
    influencer_id = request.args.get('id')  

    if request.method == 'POST':
        influencer_id = request.form.get('influencer_id')
        if not influencer_id:                            
            return "influencer ID is required", 400     

        user = Sponsor.query.get(user_id)         
        influencer=Influencer.query.get(influencer_id)     
        if not user:                                 
            return "Sponsor not found", 404       
        if not influencer:                             
            return "Influencer not found", 404          

        
        campaign_id = request.form.get('campaign_id')
        messages=request.form.get('messages')
        requirements=request.form.get('requirements')
        payment=request.form.get('payment')
        
        if not campaign_id or not messages or not requirements or not payment:
            return "Please fill out all fields.", 400
        
        existing_request = Ad_request.query.filter_by(
            sponsor_id=user_id,
            campaign_id=campaign_id
        ).first()
        if existing_request:
            return "A request for this campaign has already been made to this influencer", 400

        new_inf_req=Ad_request(campaign_id=campaign_id, messages=messages,requirements=requirements,payment=payment,influencer_id=influencer_id,sponsor_id=user_id,status='Pending')
        db.session.add(new_inf_req)
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            return str(e)
        return redirect(url_for('sponsor_find', id=user_id))
        
    if not user_id:
        return "User ID is required", 400

    user = Sponsor.query.get(user_id)
    if not user:
        return "Sponsor not found", 404

    influencers =Influencer.query.get(influencer_id) 
    campaigns = Campaign.query.all() 
    return render_template('spon_req.html',user=user,influencers=influencers,campaigns=campaigns)


#Admin
@app.route("/admin",methods=["POST","GET"])
def admin_login():
    if request.method == "POST":
        username=request.form["username"]
        password = request.form["password"]
        if username=="Admin" and password == "adminpass":
            return redirect(url_for("admin_info"))
        else:
            return render_template("admin.html" , error="Invalid credentials")
    return render_template("admin.html")



#Admin Info
@app.route('/admin_info', methods=['GET'])
def admin_info():
    user = {'username': 'Admin'}
    flagged_influencers = Influencer.query.filter_by(flagged=True).all()
    flagged_sponsors = Sponsor.query.filter_by(flagged=True).all()
    campaigns = Campaign.query.all()
    
    return render_template('admin_dash.html', user=user, 
                           flagged_influencers=flagged_influencers, 
                           flagged_sponsors=flagged_sponsors,
                           campaigns=campaigns)
    



#Admin find 
@app.route('/admin_find', methods=['GET'])
def admin_find():
    user = {'username': 'Admin'}

    search_query = request.args.get('search')
    filter_type = request.args.get('filter')
    
    campaigns = Campaign.query
    influencers = Influencer.query
    sponsors = Sponsor.query

    if search_query:
        search_query = f"%{search_query}%"
        if filter_type == "CAMPAIGNS":
            campaigns = campaigns.filter(Campaign.name.ilike(search_query) | Campaign.description.ilike(search_query))
        elif filter_type == "INFLUENCERS":
            influencers = influencers.filter(Influencer.username.ilike(search_query) | Influencer.niche.ilike(search_query))
        elif filter_type == "SPONSORS":
            sponsors = sponsors.filter(Sponsor.username.ilike(search_query) | Sponsor.industry.ilike(search_query))
        else:
            campaigns = campaigns.filter(Campaign.name.ilike(search_query) | Campaign.description.ilike(search_query))
            influencers = influencers.filter(Influencer.username.ilike(search_query) | Influencer.niche.ilike(search_query))
            sponsors = sponsors.filter(Sponsor.username.ilike(search_query) | Sponsor.industry.ilike(search_query))

    campaigns = campaigns.all()
    influencers = influencers.all()
    sponsors = sponsors.all()

    return render_template('admin_find.html',user=user, campaigns=campaigns, influencers=influencers, sponsors=sponsors)


#sponsor details for admin
@app.route('/spon_details/<int:id>')
def spon_details(id):
    sponsor = Sponsor.query.get(id)  
    if not sponsor:
        return "Sponsor not found", 404
    
    return render_template('spon_details.html', sponsor=sponsor)

#Influencer details foe admin
@app.route('/inf_admin_details/<int:id>')
def inf_admin_details(id):   
    influencer = Influencer.query.get(id)  
    if not influencer:
        return "Influencer not found", 404
    
    return render_template('influencer_details.html', influencer=influencer)



#campaign Details for admin
@app.route('/camp_admin_details/<int:id>')
def camp_admin_details(id):
    campaign = Campaign.query.get(id)  
    if not campaign:
        return "Campaign not found", 404
    return render_template('camp_details.html', campaign=campaign)


#Flag influencer
@app.route('/flag_influencer/<int:id>', methods=['POST'])
def flag_influencer(id):
    influencer = Influencer.query.get(id)
    if not influencer:
        return "Influencer not found", 404
    influencer.flagged = not influencer.flagged
    db.session.commit()
    return redirect(url_for('admin_find'))


#Flag sponsor
@app.route('/flag_sponsor/<int:id>', methods=['POST'])
def flag_sponsor(id):
    sponsor = Sponsor.query.get(id)
    if not sponsor:
        return "Sponsor not found", 404
    sponsor.flagged = not sponsor.flagged
    db.session.commit()
    return redirect(url_for('admin_find'))


#Stats
@app.route('/stats')
def show_stats():
    influencers=Influencer.query.all()
    category_counts={}
    for influencer in influencers:
        category=influencer.category
        if category in category_counts:
            category_counts[category] += 1
        else:
            category_counts[category] = 1
    categories = list(category_counts.keys())
    counts = list(category_counts.values())
    
    plt.figure(figsize=(7, 5))
    plt.bar(categories, counts, color='skyblue')
    plt.xlabel('Category')
    plt.ylabel('Number of Influencers')
    plt.title('Number of Influencers per Category')
    plt.xticks(rotation=45, ha='right')
    plt.savefig('static/img1.png')
    plt.close()
    
    return render_template("stats.html")

#admin stats
@app.route('/campaign_stats')
def campaign_stats():
    ad_requests = Ad_request.query.all()
    campaigns = Campaign.query.all()

    campaign_request_counts = {}
    for ad_request in ad_requests:
        if ad_request.campaign_id in campaign_request_counts:
            campaign_request_counts[ad_request.campaign_id] += 1
        else:
            campaign_request_counts[ad_request.campaign_id] = 1

    campaign_names = []
    request_counts = []
    for campaign in campaigns:
        campaign_names.append(campaign.name)
        request_counts.append(campaign_request_counts.get(campaign.campaign_id, 0))

    plt.figure(figsize=(8, 5))
    plt.bar(campaign_names, request_counts, color='skyblue')
    plt.xlabel('Campaigns')
    plt.ylabel('Number of Ad Requests')
    plt.title('Number of Ad Requests per Campaign')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig('static/campaign_stats.png')
    plt.close()

    return render_template("campaign_stats.html")
