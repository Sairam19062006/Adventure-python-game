from flask import Flask, render_template, request, redirect, url_for, session
from game_logic import Game
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)

@app.before_request
def before_request():
    if 'game' not in session:
        session['game'] = Game().to_dict()
    if 'last_response' not in session:
        session['last_response'] = None

@app.route('/')
def index():
    game = Game.from_dict(session['game'])
    response = session.get('last_response')
    session['last_response'] = None  # Clear after showing once
    
    return render_template('index.html',
                         scene=game.current_scene,
                         description=game.get_scene_description(),
                         choices=game.get_current_choices(),
                         player=game.player,
                         response=response)

@app.route('/action', methods=['POST'])
def action():
    game = Game.from_dict(session['game'])
    choice = request.form.get('choice')
    
    if choice == 'inventory':
        return redirect(url_for('inventory'))
    
    response = game.handle_choice(choice)
    session['game'] = game.to_dict()
    session['last_response'] = response
    
    if game.game_over:
        return redirect(url_for('game_over'))
    return redirect(url_for('index'))

@app.route('/inventory')
def inventory():
    game = Game.from_dict(session['game'])
    return render_template('inventory.html',
                         inventory=game.player.inventory,
                         achievements=game.player.achievements,
                         player=game.player)

@app.route('/game_over')
def game_over():
    game = Game.from_dict(session['game'])
    return render_template('game_over.html',
                         outcome=game.outcome,
                         description=game.outcome_description,
                         player=game.player)

@app.route('/restart', methods=['POST'])
def restart():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)