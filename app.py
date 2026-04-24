import os
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Database config - uses Heroku DATABASE_URL env var
database_url = os.environ.get('DATABASE_URL', 'sqlite:///local.db')
# Fix for Heroku postgres:// -> postgresql://
if database_url.startswith('postgres://'):
      database_url = database_url.replace('postgres://', 'postgresql://', 1)
  app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- Models ---

class Retailer(db.Model):
      __tablename__ = 'retailers'
      id = db.Column(db.Integer, primary_key=True)
      name = db.Column(db.String(255), nullable=False)
      website = db.Column(db.String(255), nullable=False)
      city = db.Column(db.String(255), nullable=False)
      state = db.Column(db.String(255), nullable=False)

    def to_dict(self):
              return {
                            'id': self.id,
                            'name': self.name,
                            'website': self.website,
                            'city': self.city,
                            'state': self.state
              }

class VisibilityScore(db.Model):
      __tablename__ = 'visibility_scores'
      id = db.Column(db.Integer, primary_key=True)
      retailer_id = db.Column(db.Integer, db.ForeignKey('retailers.id'), nullable=False)
      date = db.Column(db.Date, nullable=False)
      avg_mentions = db.Column(db.Float, nullable=False)
      avg_sentiment_score = db.Column(db.Float, nullable=False)

    def to_dict(self):
              return {
                            'id': self.id,
                            'retailer_id': self.retailer_id,
                            'date': self.date.isoformat(),
                            'avg_mentions': self.avg_mentions,
                            'avg_sentiment_score': self.avg_sentiment_score
              }

# --- Routes ---

@app.route('/')
def index():
      return jsonify({'message': 'Retailer AI Visibility Tool API is running!'})

@app.route('/retailers', methods=['GET'])
def get_retailers():
      retailers = Retailer.query.all()
      return jsonify([r.to_dict() for r in retailers])

@app.route('/retailers/<int:retailer_id>', methods=['GET'])
def get_retailer(retailer_id):
      retailer = Retailer.query.get(retailer_id)
      if retailer:
                return jsonify(retailer.to_dict())
            return jsonify({'error': 'Retailer not found'}), 404

@app.route('/retailers', methods=['POST'])
def create_retailer():
      data = request.get_json()
    retailer = Retailer(
              name=data['name'],
              website=data['website'],
              city=data['city'],
              state=data['state']
    )
    db.session.add(retailer)
    db.session.commit()
    return jsonify(retailer.to_dict()), 201

@app.route('/retailers/<int:retailer_id>/visibility_scores', methods=['GET'])
def get_visibility_scores(retailer_id):
      start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    query = VisibilityScore.query.filter_by(retailer_id=retailer_id)
    if start_date:
              query = query.filter(VisibilityScore.date >= start_date)
          if end_date:
                    query = query.filter(VisibilityScore.date <= end_date)
                scores = query.all()
    return jsonify([s.to_dict() for s in scores])

@app.route('/retailers/<int:retailer_id>/visibility_scores', methods=['POST'])
def create_visibility_score(retailer_id):
      data = request.get_json()
    score = VisibilityScore(
              retailer_id=retailer_id,
              date=data['date'],
              avg_mentions=data['avg_mentions'],
              avg_sentiment_score=data['avg_sentiment_score']
    )
    db.session.add(score)
    db.session.commit()
    return jsonify({'id': score.id}), 201

if __name__ == '__main__':
      with app.app_context():
                db.create_all()
            app.run(debug=False)
