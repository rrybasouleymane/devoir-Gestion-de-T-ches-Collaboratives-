from django import forms
from .models import Tache
from django.contrib.auth import get_user_model

Utilisateur = get_user_model()


class FormulaireTache(forms.ModelForm):
    """
    Formulaire pour créer/modifier une tâche
    """
    date_limite = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        label="Date limite"
    )

    class Meta:
        model = Tache
        fields = ('titre', 'description', 'assignee_a', 'date_limite', 'statut')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        self.projet = kwargs.pop('projet', None)
        self.utilisateur = kwargs.pop('utilisateur', None)
        super().__init__(*args, **kwargs)

        # Filtrer les assignés aux membres du projet
        if self.projet:
            self.fields['assignee_a'].queryset = self.projet.membres.all()
            self.fields['assignee_a'].label = "Assigner à"
            self.fields['assignee_a'].required = False

        # Les étudiants ne peuvent pas assigner à des professeurs
        if self.utilisateur and self.utilisateur.est_etudiant:
            self.fields['assignee_a'].queryset = self.fields['assignee_a'].queryset.filter(
                type_utilisateur='ETUDIANT'
            )

    def save(self, commit=True):
        tache = super().save(commit=False)
        if self.projet:
            tache.projet = self.projet
        if commit:
            tache.save()
        return tache