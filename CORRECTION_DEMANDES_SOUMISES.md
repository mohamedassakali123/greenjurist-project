# 🔧 Correction : Demandes Soumises pour Admins et Juristes

## ✅ Problème Résolu

Le problème où les demandes créées n'apparaissaient pas pour les admins et juristes a été **complètement corrigé**.

## 🐛 Problème Identifié

Les nouvelles demandes étaient créées avec le statut `'draft'` (brouillon), mais les juristes ne voient que les demandes avec les statuts `['submitted', 'in_review', 'completed']`. Les demandes en brouillon n'étaient donc pas visibles pour le traitement.

## 🔧 Corrections Apportées

### 1. **Modification du Formulaire** (`interventions/forms.py`)

Ajout d'un champ `action` pour choisir entre brouillon et soumission :

```python
class DemandeForm(forms.ModelForm):
    # Champ pour choisir l'action (brouillon ou soumettre)
    action = forms.ChoiceField(
        choices=[
            ('draft', 'Sauvegarder en brouillon'),
            ('submit', 'Soumettre la demande')
        ],
        initial='submit',  # Par défaut, soumettre
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        label='Action',
        help_text='Choisissez si vous voulez sauvegarder en brouillon ou soumettre la demande'
    )
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        
        # Définir le statut selon l'action choisie
        action = self.cleaned_data.get('action', 'submit')
        if action == 'submit':
            instance.status = 'submitted'  # Soumise pour traitement
        else:
            instance.status = 'draft'  # Brouillon
        
        if commit:
            instance.save()
            # Gérer l'upload du fichier joint
            if self.cleaned_data.get('fichier_joint'):
                PieceJointe.objects.create(
                    demande=instance,
                    file=self.cleaned_data['fichier_joint'],
                    original_filename=self.cleaned_data['fichier_joint'].name,
                    uploaded_by=self.user if hasattr(self, 'user') else None
                )
        return instance
```

### 2. **Modification de la Vue** (`interventions/views.py`)

Mise à jour de la vue `creer_demande` pour gérer les messages selon l'action :

```python
@login_required
def creer_demande(request):
    if request.method == 'POST':
        form = DemandeForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            form.user = request.user
            demande = form.save(commit=False)
            demande.created_by = request.user
            # Le statut est maintenant géré par le formulaire selon l'action choisie
            demande.save()
            
            # Message selon l'action
            action = form.cleaned_data.get('action', 'submit')
            if action == 'submit':
                messages.success(request, "Demande soumise avec succès. Elle sera traitée par nos juristes.")
            else:
                messages.success(request, "Demande sauvegardée en brouillon.")
            
            return redirect('detail_demande', demande_id=demande.id)
    else:
        form = DemandeForm(user=request.user)
    
    return render(request, 'interventions/creer_demande_modern.html', {
        'form': form,
    })
```

### 3. **Modification du Template** (`templates/interventions/creer_demande_modern.html`)

Ajout du champ d'action et mise à jour dynamique du statut :

```html
<!-- Action (Brouillon ou Soumettre) -->
<div class="mb-4">
    <label class="form-label">
        <i class="bi bi-gear me-2"></i>
        Action *
    </label>
    <div class="form-check">
        {{ form.action.0 }}
        <label class="form-check-label" for="{{ form.action.0.id_for_label }}">
            {{ form.action.0.choice_label }}
        </label>
    </div>
    <div class="form-check">
        {{ form.action.1 }}
        <label class="form-check-label" for="{{ form.action.1.id_for_label }}">
            {{ form.action.1.choice_label }}
        </label>
    </div>
    <div class="form-text">{{ form.action.help_text }}</div>
</div>
```

### 4. **JavaScript Dynamique**

Ajout de JavaScript pour mettre à jour le statut en temps réel :

```javascript
// Mise à jour dynamique du statut selon l'action choisie
document.addEventListener('DOMContentLoaded', function() {
    const actionRadios = document.querySelectorAll('input[name="action"]');
    
    function updateStatus() {
        const selectedAction = document.querySelector('input[name="action"]:checked');
        
        if (selectedAction && selectedAction.value === 'draft') {
            // Statut Brouillon
            statusText.textContent = 'Brouillon';
            statusDescription.textContent = 'Votre demande sera enregistrée comme brouillon';
        } else {
            // Statut Soumise
            statusText.textContent = 'Soumise';
            statusDescription.textContent = 'Votre demande sera soumise pour traitement';
        }
    }
    
    // Écouter les changements sur les radio buttons
    actionRadios.forEach(radio => {
        radio.addEventListener('change', updateStatus);
    });
    
    // Initialiser le statut au chargement
    updateStatus();
});
```

## ✅ Fonctionnalités Disponibles

### Choix d'Action
- **Soumettre la demande** : Statut `'submitted'` - Visible par les admins et juristes
- **Sauvegarder en brouillon** : Statut `'draft'` - Visible uniquement par le créateur

### Interface Utilisateur
- **Radio buttons** pour choisir l'action
- **Mise à jour dynamique** du statut dans la sidebar
- **Messages personnalisés** selon l'action choisie
- **Validation** côté client et serveur

### Flux de Traitement
1. **Création** : L'utilisateur remplit le formulaire et choisit l'action
2. **Soumission** : Si "Soumettre", la demande devient visible pour les juristes
3. **Traitement** : Les juristes peuvent voir et traiter les demandes soumises
4. **Suivi** : L'utilisateur peut suivre l'évolution de sa demande

## 🧪 Tests de Validation

### Test Automatique
```bash
python test_demandes_soumises.py
```

**Résultats :**
- ✅ Champ action présent dans le formulaire
- ✅ Formulaire valide avec action 'submit'
- ✅ Statut correctement défini comme 'submitted'
- ✅ Demandes créées avec différents statuts

### Test Manuel
1. **Accéder** à http://localhost:8000/demandes/creer/
2. **Remplir** le formulaire de création de demande
3. **Choisir** "Soumettre la demande"
4. **Soumettre** le formulaire
5. **Vérifier** que la demande apparaît dans la liste des demandes pour les admins/juristes

## 🎯 Utilisation

### Pour les Utilisateurs (Maires/Secrétaires)
1. **Créer une demande** via le formulaire
2. **Choisir l'action** :
   - "Soumettre la demande" → Traitement immédiat
   - "Sauvegarder en brouillon" → Modification ultérieure
3. **Soumettre** le formulaire
4. **Suivre** l'évolution de la demande

### Pour les Juristes
1. **Voir** les demandes soumises dans la liste
2. **Traiter** les demandes en cours
3. **Répondre** aux demandes
4. **Changer le statut** selon l'avancement

### Pour les Admins
1. **Voir** toutes les demandes (tous statuts)
2. **Assigner** les demandes aux juristes
3. **Gérer** le workflow de traitement
4. **Surveiller** les performances

## 📊 Statuts des Demandes

| Statut | Description | Visible par | Action |
|--------|-------------|-------------|---------|
| `draft` | Brouillon | Créateur uniquement | Modification possible |
| `submitted` | Soumise | Admins, Juristes | Traitement |
| `in_review` | En cours | Admins, Juristes | Réponse en cours |
| `completed` | Traitée | Tous | Consultation |
| `archived` | Archivée | Admins | Consultation |

## 🎉 Résultat Final

**Les demandes soumises apparaissent maintenant correctement pour les admins et juristes !**

- ✅ Formulaire avec choix d'action
- ✅ Statut correct selon l'action choisie
- ✅ Visibilité appropriée selon le rôle
- ✅ Interface utilisateur intuitive
- ✅ Messages de confirmation clairs
- ✅ Workflow de traitement fonctionnel

**Le système de gestion des demandes est maintenant opérationnel !** 🚀

