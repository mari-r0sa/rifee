import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { HttpErrorResponse } from '@angular/common/http';
import { AuthService } from '../auth.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [FormsModule, RouterLink],
  template: `
    <form class="form card" (ngSubmit)="entrar()">
      <h2>Entrar</h2>
      <label>Telefone (com DDD) <input type="tel" name="telefone" [(ngModel)]="telefone" placeholder="(11) 99999-9999" required></label>
      <label>Senha <input type="password" name="senha" [(ngModel)]="senha" required></label>
      @if (erro) { <p class="erro">{{ erro }}</p> }
      <button type="submit" [disabled]="carregando">Entrar</button>
      <a routerLink="/cadastro">Criar conta</a>
    </form>
  `,
})
export class LoginComponent {
  private auth = inject(AuthService);
  private router = inject(Router);
  telefone = '';
  senha = '';
  erro = '';
  carregando = false;

  entrar() {
    this.erro = '';
    this.carregando = true;
    this.auth.login(this.telefone, this.senha).subscribe({
      next: (r) => this.router.navigate([r.usuario.admin ? '/admin' : '/numeros']),
      error: (e: HttpErrorResponse) => {
        this.carregando = false;
        this.erro = typeof e.error?.detail === 'string' ? e.error.detail : 'Não foi possível entrar.';
      },
    });
  }
}
