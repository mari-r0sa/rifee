import { Component, inject } from '@angular/core';
import { RouterLink, RouterOutlet } from '@angular/router';
import { AuthService } from './auth.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet, RouterLink],
  template: `
    <header class="topo">
      <strong>Rifas</strong>
      <nav>
        @if (auth.autenticado) {
          <a routerLink="/numeros">Números</a>
          @if (auth.admin) { <a routerLink="/admin">Admin</a> }
          <button class="cinza" (click)="auth.logout()">Sair</button>
        } @else {
          <a routerLink="/login">Entrar</a>
          <a routerLink="/cadastro">Cadastrar</a>
        }
      </nav>
    </header>
    <main class="container"><router-outlet /></main>
  `,
  styles: [`
    .topo { display: flex; flex-wrap: wrap; gap: 8px; justify-content: space-between; align-items: center;
            background: #1f2937; color: #fff; padding: 12px 16px; }
    nav { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
    a { color: #fff; }
    button { padding: 6px 10px; }
  `],
})
export class AppComponent {
  auth = inject(AuthService);
}
